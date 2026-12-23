-- ============================================================
-- WAITING: not applied to the live project yet (written 23 Dec 2026, corrected the same day after the security
-- review, see docs/SECURITY.md).
-- This is the database part of the owner's admin console (the page /admin/ of the website, docs/ADMIN.md), and one
-- line for privacy: an account that is deleted no longer leaves the email address its person typed into a report.
-- supabase/schema.sql already contains all of it; the live project "velora" does not, so until it is applied the
-- console opens, lets the owner sign in, and then says that its server part is missing.
-- How: apply this whole file to the project as the migration "admin_console" (Claude: the Supabase tool's
-- "apply migration", which asks Robert to confirm; by hand: Supabase dashboard, SQL Editor, paste, Run).
-- What it does: adds one private table, four private helpers and ten functions for the owner; adds a log line to
-- close_report and set_bundled_hidden; adds one line to delete_my_account and one check to set_song_listed (an
-- uploader cannot put back a song that the owner took off). It deletes no table, no column and no row. Checked on
-- a local Postgres: the schema before this change plus this file gives exactly supabase/schema.sql (the two dumps
-- are equal), and 110 SQL checks pass on both. When it is applied and checked, delete this file and say so in
-- HANDOFF.md.
-- ============================================================

create table private.admin_log (
  id bigint generated always as identity primary key,
  at timestamptz not null default now(),
  actor uuid,
  action text not null check (char_length(action) between 1 and 40),
  target text check (target is null or char_length(target) <= 120),
  details jsonb not null default '{}'
);
alter table private.admin_log enable row level security;
revoke all on table private.admin_log from public, anon, authenticated;

-- True when the last "taken off the list" line in a song's record was written by the catalogue's owner
-- (admin_set_listed). Who took a song off is the one who puts it back, and the owner's take-off stays.
create function private.off_by_owner(p_song text) returns boolean
language sql stable security definer set search_path = '' as $$
  select coalesce((select r.details->>'by' = 'catalogue owner' from public.ownership_records r
                   where r.song_id = p_song and r.kind = 'unlisted' order by r.id desc limit 1), false);
$$;
revoke all on function private.off_by_owner(text) from public;

-- A copy of a JSON value in which every word that looks like an email address is blanked, in its texts and in
-- its keys. It works on the texts themselves, never on the written form of the JSON, so no typed character
-- (a line break, a quote, a backslash) can break the value.
create function private.no_address(j jsonb) returns jsonb
language plpgsql immutable set search_path = '' as $$
begin
  case jsonb_typeof(j)
    when 'string' then
      return to_jsonb(regexp_replace(j #>> '{}', '[^[:space:]<>@"\\]+@[^[:space:]<>@"\\]+', '[address]', 'g'));
    when 'array' then
      return coalesce((select jsonb_agg(private.no_address(x.e) order by x.o) from jsonb_array_elements(j) with ordinality x(e, o)), '[]'::jsonb);
    when 'object' then
      return coalesce((select jsonb_object_agg(regexp_replace(x.k, '[^[:space:]<>@"\\]+@[^[:space:]<>@"\\]+', '[address]', 'g'), private.no_address(x.v))
                       from jsonb_each(j) x(k, v)), '{}'::jsonb);
    else
      return j;
  end case;
end $$;
revoke all on function private.no_address(jsonb) from public;

-- One line in the log. No email addresses go in here: an account is named by its id only, so a deleted
-- account leaves nothing personal behind. A reason the owner types, or a song's title, could still carry
-- one, so every word that looks like an address is blanked here before the line is kept.
create function private.admin_note(p_action text, p_target text, p_details jsonb default '{}') returns void
language sql security definer set search_path = '' as $$
  insert into private.admin_log (actor, action, target, details)
  values ((select auth.uid()), p_action,
          left(regexp_replace(p_target, '[^[:space:]<>@"\\]+@[^[:space:]<>@"\\]+', '[address]', 'g'), 120),
          private.no_address(coalesce(p_details, '{}'::jsonb)));
$$;
revoke all on function private.admin_note(text, text, jsonb) from public;

-- Stops unless the caller is the owner, and answers the owner's id. With p_fresh it also stops unless the
-- password (or a second step) was given in the last 30 minutes. The sign-in token says when ("amr"); a token
-- that comes without that list is refused.
create function private.need_owner(p_fresh boolean default false) returns uuid
language plpgsql stable security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); c jsonb; t numeric;
begin
  if uid is null or not private.is_owner(uid) then raise exception 'Only the owner can do this.' using errcode = '42501'; end if;
  if coalesce(p_fresh, false) then
    begin c := (select auth.jwt()); exception when others then c := null; end;
    if jsonb_typeof(c->'amr') = 'array' then
      select max((m->>'timestamp')::numeric) into t from jsonb_array_elements(c->'amr') m
      where m->>'method' in ('password', 'totp') and m->>'timestamp' ~ '^[0-9]{1,12}$';
    end if;
    if t is null or t < extract(epoch from now()) - 1800 then raise exception 'Type your password again to go on.'; end if;
  end if;
  return uid;
end $$;
revoke all on function private.need_owner(boolean) from public;

-- The owner: the numbers for the first screen, and the last five changes.
create function public.admin_overview() returns json
language plpgsql stable security definer set search_path = '' as $$
begin
  perform private.need_owner();
  return json_build_object(
    'now', now(),
    'reports', json_build_object('open', (select count(*) from private.reports where status = 'open'),
                                 'handled', (select count(*) from private.reports where status = 'handled')),
    'songs', json_build_object('bundled', (select count(*) from private.bundled_songs),
                               'hidden', (select count(*) from private.hidden_songs),
                               'uploaded', (select count(*) from public.songs where status = 'published'),
                               'unlisted', (select count(*) from public.songs where status = 'unlisted'),
                               'drafts', (select count(*) from public.songs where status = 'draft')),
    'people', json_build_object('all', (select count(*) from public.profiles),
                                'week', (select count(*) from public.profiles where created_at > now() - interval '7 days'),
                                'month', (select count(*) from public.profiles where created_at > now() - interval '30 days'),
                                'creators', (select count(*) from public.profiles where role = 'creator'),
                                'news', (select count(*) from public.profiles where news),
                                'paused', (select count(*) from public.profiles where paused_until > now())),
    'shop', (select json_build_object('open', s.open, 'currency', s.currency, 'rent', s.rent_cents, 'buy', s.buy_cents,
                                      'premium', s.premium_cents, 'rent_days', s.rent_days) from private.shop s where s.id = 1),
    'money', json_build_object('licenses', (select count(*) from public.licenses where status = 'active' and type <> 'premium'),
                               'members', (select count(*) from public.entitlements where premium_until > now())),
    'last', coalesce((select json_agg(json_build_object('at', x.at, 'action', x.action, 'target', x.target, 'details', x.details) order by x.id desc)
                      from (select * from private.admin_log order by id desc limit 5) x), '[]'::json));
end $$;

-- The owner: every song. The bundled ones with their switch, the uploaded ones with their uploader's name (no email).
create function public.admin_songs() returns json
language plpgsql stable security definer set search_path = '' as $$
begin
  perform private.need_owner();
  return json_build_object(
    'bundled', coalesce((select json_agg(json_build_object('id', b.id, 'title', b.title, 'hidden', h.song_id is not null,
                 'reason', h.reason, 'at', h.hidden_at) order by b.id)
               from private.bundled_songs b left join private.hidden_songs h on h.song_id = b.id), '[]'::json),
    'uploaded', coalesce((select json_agg(json_build_object('id', s.id, 'status', s.status,
                 'off_by', case when s.status <> 'unlisted' then null
                                when s.owner_id = (select auth.uid()) or private.off_by_owner(s.id) then 'owner' else 'uploader' end,
                 'title', s.title || case when coalesce(s.version, '') <> '' then ' (' || s.version || ')' else '' end,
                 'artist', (select a.name from public.artists a where a.id = s.artist_id), 'art', s.cover_path,
                 'explicit', s.explicit, 'adult', s.adult, 'genre', s.genre, 'tags', s.moods, 'published_at', s.published_at,
                 'owner', s.owner_id, 'by', (select p.display_name from public.profiles p where p.id = s.owner_id))
                 order by s.published_at desc nulls last)
               from public.songs s where s.status <> 'draft'), '[]'::json));
end $$;

-- The owner: take any uploaded song off the public list, or put it back (an uploader's own switch is
-- set_song_listed). The song, its files and its ownership records stay, and the change joins the song's record
-- chain. The reason stays in the admin log: a record can be read by everyone once the song is listed again.
-- Who took a song off puts it back: the uploader cannot undo the owner's take-off, and the owner does not put
-- back a song that its uploader took off (the uploader may have withdrawn it).
create function public.admin_set_listed(p_song text, p_listed boolean, p_reason text default null) returns text
language plpgsql security definer set search_path = '' as $$
declare uid uuid := private.need_owner(); s public.songs; v_title text; v_artist text;
        why text := nullif(left(btrim(regexp_replace(coalesce(p_reason, ''), '[[:cntrl:]<>]', ' ', 'g')), 500), '');
begin
  select * into s from public.songs where id = p_song for update;
  if not found or s.status = 'draft' then raise exception 'This song was not found.' using errcode = '22023'; end if;
  v_title := s.title || case when coalesce(s.version, '') <> '' then ' (' || s.version || ')' else '' end;
  select a.name into v_artist from public.artists a where a.id = s.artist_id;
  if coalesce(p_listed, false) and s.status = 'unlisted' then
    if s.owner_id <> uid and not private.off_by_owner(s.id) then
      raise exception 'Its uploader took this song off the list. Only the uploader puts it back.' using errcode = '22023';
    end if;
    update public.songs set status = 'published', updated_at = now() where id = s.id;
    perform private.add_record(s.id, s.owner_id, 'relisted', v_title, v_artist, s.holder, jsonb_build_object('by', 'catalogue owner'));
    perform private.admin_note('song_listed', s.id, jsonb_build_object('title', v_title));
  elsif not coalesce(p_listed, false) and s.status = 'published' then
    update public.songs set status = 'unlisted', updated_at = now() where id = s.id;
    perform private.add_record(s.id, s.owner_id, 'unlisted', v_title, v_artist, s.holder, jsonb_build_object('by', 'catalogue owner'));
    perform private.admin_note('song_unlisted', s.id, jsonb_strip_nulls(jsonb_build_object('title', v_title, 'reason', why)));
  end if;
  return (select status from public.songs where id = s.id);
end $$;

-- The owner: a report that was closed goes back to "open".
create function public.admin_reopen_report(p_id bigint) returns text
language plpgsql security definer set search_path = '' as $$
declare uid uuid := private.need_owner(); v_song text;
begin
  update private.reports set status = 'open', handled_at = null where id = p_id returning song_id into v_song;
  if not found then raise exception 'No such report.' using errcode = '22023'; end if;
  perform private.admin_note('report_reopened', p_id::text, jsonb_build_object('song', v_song));
  return 'open';
end $$;

-- The owner, password typed in the last 30 minutes: the accounts, newest first.
-- p_filter: all, creators, news, paused, unconfirmed. p_search looks in the email and the name.
create function public.admin_people(p_search text default null, p_filter text default 'all', p_limit integer default 50, p_offset integer default 0) returns json
language plpgsql stable security definer set search_path = '' as $$
declare q text := lower(btrim(coalesce(p_search, ''))); f text := lower(btrim(coalesce(p_filter, 'all')));
        lim integer := least(greatest(coalesce(p_limit, 50), 1), 200); skip integer := greatest(coalesce(p_offset, 0), 0);
begin
  perform private.need_owner(true);
  return (
    with m as (
      select u.id, u.email, u.created_at, u.email_confirmed_at, u.last_sign_in_at, p.display_name, p.role, p.news, p.paused_until, p.terms_version
      from auth.users u join public.profiles p on p.id = u.id
      where (q = '' or position(q in lower(coalesce(u.email, ''))) > 0 or position(q in lower(coalesce(p.display_name, ''))) > 0)
        and (f = 'all' or (f = 'creators' and p.role in ('creator', 'owner')) or (f = 'news' and p.news)
             or (f = 'paused' and p.paused_until > now()) or (f = 'unconfirmed' and u.email_confirmed_at is null))
    )
    select json_build_object('total', (select count(*) from m),
      'rows', coalesce((select json_agg(json_build_object('id', x.id, 'email', x.email, 'name', x.display_name, 'role', x.role,
                 'joined', x.created_at, 'confirmed', x.email_confirmed_at is not null, 'seen', x.last_sign_in_at, 'news', x.news,
                 'paused', coalesce(x.paused_until > now(), false), 'terms', x.terms_version,
                 'songs', (select count(*) from public.songs s where s.owner_id = x.id and s.status <> 'draft'),
                 'premium', exists (select 1 from public.entitlements e where e.user_id = x.id and e.premium_until > now()),
                 'licenses', (select count(*) from public.licenses l where l.user_id = x.id)) order by x.created_at desc, x.id)
               from (select * from m order by created_at desc, id limit lim offset skip) x), '[]'::json)));
end $$;

-- The owner, password typed in the last 30 minutes: the addresses that asked for news by email. Only confirmed
-- addresses, and nobody who is taking a break. Each time the list is taken, the log says so.
create function public.admin_news_list() returns json
language plpgsql security definer set search_path = '' as $$
declare uid uuid := private.need_owner(true); d json;
begin
  select coalesce(json_agg(json_build_object('email', u.email, 'name', p.display_name, 'since', p.news_at) order by p.news_at desc nulls last, u.email), '[]'::json) into d
  from public.profiles p join auth.users u on u.id = p.id
  where p.news and u.email_confirmed_at is not null and (p.paused_until is null or p.paused_until <= now());
  perform private.admin_note('news_list_taken', null, jsonb_build_object('count', json_array_length(d)));
  return d;
end $$;

-- The owner, password typed in the last 30 minutes: everything kept about one account, for a person who asks
-- what we hold about them. The log says that it was taken.
create function public.admin_person(p_user uuid) returns json
language plpgsql security definer set search_path = '' as $$
declare uid uuid := private.need_owner(true); d json;
begin
  select json_build_object(
    'taken_at', now(),
    'account', json_build_object('id', u.id, 'email', u.email, 'created_at', u.created_at, 'email_confirmed_at', u.email_confirmed_at, 'last_sign_in_at', u.last_sign_in_at),
    'profile', (select json_build_object('name', p.display_name, 'role', p.role, 'created_at', p.created_at, 'agreed_at', p.agreed_at,
                  'terms_version', p.terms_version, 'news', p.news, 'news_at', p.news_at, 'paused_until', p.paused_until)
                from public.profiles p where p.id = u.id),
    'premium', (select json_build_object('premium_until', e.premium_until, 'updated_at', e.updated_at) from public.entitlements e where e.user_id = u.id),
    'licenses', coalesce((select json_agg(json_build_object('id', l.id, 'song_id', l.song_id, 'song_title', l.song_title, 'type', l.type, 'buyer_name', l.buyer_name,
                  'buyer_email', l.buyer_email, 'issued_at', l.issued_at, 'valid_until', l.valid_until, 'status', l.status,
                  'amount_cents', l.amount_cents, 'currency', l.currency) order by l.issued_at) from public.licenses l where l.user_id = u.id), '[]'::json),
    'artists', coalesce((select json_agg(json_build_object('id', a.id, 'name', a.name, 'tagline', a.tagline, 'bio', a.bio, 'created_at', a.created_at) order by a.created_at)
                 from public.artists a where a.owner_id = u.id), '[]'::json),
    'songs', coalesce((select json_agg(json_build_object('id', s.id, 'title', s.title, 'status', s.status, 'created_at', s.created_at, 'published_at', s.published_at,
                 'holder', s.holder, 'credits', s.credits) order by s.created_at) from public.songs s where s.owner_id = u.id), '[]'::json),
    'reports_sent', coalesce((select json_agg(json_build_object('id', r.id, 'song_id', r.song_id, 'reason', r.reason, 'details', r.details, 'contact', r.contact,
                 'created_at', r.created_at, 'status', r.status) order by r.created_at) from private.reports r where r.user_id = u.id), '[]'::json))
  into d from auth.users u where u.id = p_user;
  if d is null then raise exception 'This account was not found.' using errcode = '22023'; end if;
  perform private.admin_note('person_data_taken', p_user::text, '{}'::jsonb);
  return d;
end $$;

-- The owner, password typed in the last 30 minutes: let an account upload songs (creator), or take that back
-- (listener). The owner's own account is never changed here, and nobody becomes a second owner.
create function public.admin_set_role(p_user uuid, p_role text) returns text
language plpgsql security definer set search_path = '' as $$
declare uid uuid := private.need_owner(true); r text := lower(btrim(coalesce(p_role, ''))); cur text;
begin
  if r not in ('listener', 'creator') then raise exception 'Choose listener or creator.' using errcode = '22023'; end if;
  select p.role into cur from public.profiles p where p.id = p_user for update;
  if not found then raise exception 'This account was not found.' using errcode = '22023'; end if;
  if cur = 'owner' then raise exception 'The owner account stays the owner.' using errcode = '42501'; end if;
  if cur <> r then
    update public.profiles set role = r where id = p_user;
    perform private.admin_note('role_changed', p_user::text, jsonb_build_object('from', cur, 'to', r));
  end if;
  return r;
end $$;

-- The owner, password typed in the last 30 minutes: delete an account for a person who asked for it. The
-- account's email must be sent along, so a wrong row cannot be deleted by a slip. Never the owner. Not an
-- account with songs on record (ownership records cannot be removed), and not while Premium is still being paid.
-- Goes: the sign-in, the profile, Premium, the artist names, unfinished drafts, and the email address typed
-- into a report. Stays: licenses that were paid for and reports the person sent, both without the account, as
-- the privacy page says.
create function public.admin_delete_account(p_user uuid, p_email text) returns text
language plpgsql security definer set search_path = '' as $$
declare uid uuid := private.need_owner(true); v_email text;
begin
  select u.email into v_email from auth.users u where u.id = p_user;
  if not found then raise exception 'This account was not found.' using errcode = '22023'; end if;
  if private.is_owner(p_user) then raise exception 'The owner account cannot be deleted.' using errcode = '42501'; end if;
  if lower(btrim(coalesce(p_email, ''))) is distinct from lower(btrim(coalesce(v_email, ''))) or coalesce(v_email, '') = '' then
    raise exception 'The email does not match this account.' using errcode = '22023'; end if;
  if exists (select 1 from public.songs s where s.owner_id = p_user and s.status <> 'draft') then
    raise exception 'This account has songs on record. Their ownership records cannot be removed, so the account stays. Take its songs off the list (Songs) and set the account back to listener instead.' using errcode = '42501'; end if;
  if exists (select 1 from public.entitlements e where e.user_id = p_user and e.premium_until > now()) then
    raise exception 'Premium is still being paid on this account. Stop it at the payment provider first, then delete the account.' using errcode = '42501'; end if;
  update private.reports set contact = null where user_id = p_user;
  delete from public.songs s where s.owner_id = p_user and s.status = 'draft';
  delete from public.artists a where a.owner_id = p_user;
  delete from auth.users where id = p_user;
  perform private.admin_note('account_deleted', p_user::text, '{}'::jsonb);
  return 'deleted';
end $$;

-- The owner: what was changed from the admin console, newest first.
create function public.admin_history(p_limit integer default 100) returns json
language plpgsql stable security definer set search_path = '' as $$
begin
  perform private.need_owner();
  return coalesce((select json_agg(json_build_object('id', x.id, 'at', x.at, 'action', x.action, 'target', x.target, 'details', x.details) order by x.id desc)
                   from (select * from private.admin_log order by id desc limit least(greatest(coalesce(p_limit, 100), 1), 500)) x), '[]'::json);
end $$;

-- The two older owner functions now write a line to the log as well. Nothing else in them changed.
create or replace function public.close_report(p_id bigint, p_note text default null) returns text
language plpgsql security definer set search_path = '' as $$
declare uid uuid := (select auth.uid());
begin
  if uid is null or not private.is_owner(uid) then raise exception 'Only the owner can do this.' using errcode = '42501'; end if;
  update private.reports set status = 'handled', handled_at = now(),
    note = nullif(left(btrim(regexp_replace(coalesce(p_note, ''), '[[:cntrl:]<>]', ' ', 'g')), 1000), '') where id = p_id;
  if not found then raise exception 'No such report.' using errcode = '22023'; end if;
  perform private.admin_note('report_closed', p_id::text, (select jsonb_build_object('song', r.song_id) from private.reports r where r.id = p_id));
  return 'handled';
end $$;

create or replace function public.set_bundled_hidden(p_song text, p_hidden boolean, p_reason text default null) returns text
language plpgsql security definer set search_path = '' as $$
declare uid uuid := (select auth.uid());
begin
  if uid is null or not private.is_owner(uid) then raise exception 'Only the owner can do this.' using errcode = '42501'; end if;
  if not exists (select 1 from private.bundled_songs b where b.id = p_song) then raise exception 'Unknown song.' using errcode = '22023'; end if;
  if coalesce(p_hidden, false) then
    insert into private.hidden_songs (song_id, reason) values (p_song, nullif(left(btrim(regexp_replace(coalesce(p_reason, ''), '[[:cntrl:]<>]', ' ', 'g')), 500), ''))
    on conflict (song_id) do update set reason = excluded.reason, hidden_at = now();
    perform private.admin_note('song_hidden', p_song, (select jsonb_strip_nulls(jsonb_build_object('reason', h.reason)) from private.hidden_songs h where h.song_id = p_song));
    return 'hidden';
  end if;
  delete from private.hidden_songs where song_id = p_song;
  if found then perform private.admin_note('song_shown', p_song); end if;
  return 'shown';
end $$;

-- An account that is deleted, by its owner (below) or by the catalogue's owner (above), no longer leaves the email
-- address that the person typed into a report. Nothing else in delete_my_account changed.
create or replace function public.delete_my_account() returns text
language plpgsql security definer set search_path = '' as $$
declare uid uuid := (select auth.uid());
begin
  if uid is null then raise exception 'Sign in first.' using errcode = '28000'; end if;
  if exists (select 1 from public.profiles p where p.id = uid and p.role = 'owner') then
    raise exception 'The owner account cannot be deleted from the site.' using errcode = '42501'; end if;
  if exists (select 1 from public.songs s where s.owner_id = uid) then
    raise exception 'This account has uploaded songs, so it cannot be deleted from the site. Write to us and we close it for you.' using errcode = '42501'; end if;
  -- Not while Premium is still running: the monthly payment would go on without an account.
  if exists (select 1 from public.entitlements e where e.user_id = uid and e.premium_until > now()) then
    raise exception 'Premium is still running on this account. Cancel it first (Manage or cancel Premium). When the paid time has ended you can delete the account, or write to us and we do it for you.' using errcode = '42501'; end if;
  -- A report this person sent stays (without the account), but not the email address typed into it:
  -- the account page says the address is gone from the server at once.
  update private.reports set contact = null where user_id = uid;
  delete from public.artists a where a.owner_id = uid;
  delete from auth.users where id = uid;
  return 'deleted';
end $$;

-- The uploader's own switch no longer undoes the owner's take-off (found by the security review of 23 Dec 2026):
-- one check was added. Nothing else in set_song_listed changed.
create or replace function public.set_song_listed(p_song text, p_listed boolean) returns text
language plpgsql security definer set search_path = '' as $$
declare uid uuid := (select auth.uid()); s public.songs; v_title text; v_artist text;
begin
  if uid is null or not private.can_upload(uid) then raise exception 'Only an uploader account can do this.' using errcode = '42501'; end if;
  select * into s from public.songs where id = p_song and owner_id = uid for update;
  if not found or s.status = 'draft' then raise exception 'This song was not found.'; end if;
  v_title := s.title || case when coalesce(s.version, '') <> '' then ' (' || s.version || ')' else '' end;
  select a.name into v_artist from public.artists a where a.id = s.artist_id;
  if p_listed and s.status = 'unlisted' then
    if not private.is_owner(uid) and private.off_by_owner(s.id) then
      raise exception 'The owner of the catalogue took this song off the list, so it stays off. Write to us if you think that is a mistake.' using errcode = '42501';
    end if;
    update public.songs set status = 'published', updated_at = now() where id = s.id;
    perform private.add_record(s.id, uid, 'relisted', v_title, v_artist, s.holder, '{}'::jsonb);
  elsif not p_listed and s.status = 'published' then
    update public.songs set status = 'unlisted', updated_at = now() where id = s.id;
    perform private.add_record(s.id, uid, 'unlisted', v_title, v_artist, s.holder, '{}'::jsonb);
  end if;
  return (select status from public.songs where id = s.id);
end $$;

-- The admin console: signed-in callers only, and each function itself lets only the owner through.
revoke all on function public.admin_overview(), public.admin_songs(), public.admin_set_listed(text, boolean, text), public.admin_reopen_report(bigint),
  public.admin_people(text, text, integer, integer), public.admin_news_list(), public.admin_person(uuid), public.admin_set_role(uuid, text),
  public.admin_delete_account(uuid, text), public.admin_history(integer) from public, anon, authenticated;
grant execute on function public.admin_overview(), public.admin_songs(), public.admin_set_listed(text, boolean, text), public.admin_reopen_report(bigint),
  public.admin_people(text, text, integer, integer), public.admin_news_list(), public.admin_person(uuid), public.admin_set_role(uuid, text),
  public.admin_delete_account(uuid, text), public.admin_history(integer) to authenticated;

-- ---------- After applying: the check ----------
-- select p.proname, md5(p.prosrc) from pg_proc p join pg_namespace n on n.oid = p.pronamespace
-- where (n.nspname = 'public' and (p.proname like 'admin\_%' or p.proname in ('close_report', 'set_bundled_hidden', 'delete_my_account', 'set_song_listed')))
--    or (n.nspname = 'private' and p.proname in ('admin_note', 'need_owner', 'off_by_owner', 'no_address')) order by 1;
-- must give these 18 lines (the same file loaded on a local Postgres, 23 Dec 2026):
--   admin_delete_account   c717fcb2cf8056cac4e94e9962f1ce92
--   admin_history          8556dd771ff85c0ddc637ecadf95f591
--   admin_news_list        1dff79811caeb3259b022839c29eae45
--   admin_note             17a9c4d465f7304fe8fa69fd3a40c7a6
--   admin_overview         261aa324b1531d50c4474effd2315538
--   admin_people           b30afa06a09da3f6abf54007e10c4e27
--   admin_person           d8d0edba927dd1f940af6b19ea46ab03
--   admin_reopen_report    6ae300b180ff88c9f55c7a98ed3a32a9
--   admin_set_listed       8d9089bcd192a5e74bbd186eefbce624
--   admin_set_role         cf69b37e3727a4e153f39517b9ac6a84
--   admin_songs            fdfa57271a07b2eba169b49c4cc95b2b
--   close_report           9996ca938d3fcc49d4f53ff933ee0987
--   delete_my_account      6ace7488b1745218d82814221679f91f
--   need_owner             373361a1ed21e7c39bd570c0f0a2e626
--   no_address             13d35117421b61cdc571ebe9d9689479
--   off_by_owner           faa8a1624e1ceaddd0bd1fa14b557662
--   set_bundled_hidden     09f01eed3590f092f515ea6bb295ad87
--   set_song_listed        3ef325269e8759f568cac72b22d289b5
-- Before applying, the live project gave (23 Dec 2026): close_report f0458846b7daaa4919132270d61c38e3,
-- set_bundled_hidden c17bacb8acb70cd2b8a9b66ca7f65092, set_song_listed 1393de5c1b67e350b8376e5a3ed3a556 (all three
-- equal to the schema before this change), and delete_my_account b58feed7fcaf3dafbe23ebf09728b11e (the same
-- function as the schema's, without one comment line). The same day, every table and helper this change relies on
-- was compared with the schema before this change: the ten tables are equal column by column, private.is_owner
-- and private.can_upload are equal, private.add_record is the same function without one comment.
