# My Fitness Tracker

The app stores nutrition, activity, hobby, and cycle data in Supabase
PostgreSQL. Access is restricted to verified Google accounts listed in
Streamlit Secrets.
Sport and hobby entries include optional feedback and after-activity mood.
The dashboard calendar shows thumbs-up/down feedback and mood smileys.

## Configure Supabase and sign-in

Use Python 3.11 or newer. See the [Supabase connection pooler
guide](https://supabase.com/docs/guides/database/connecting-to-postgres#connection-pooler)
and [Streamlit's OIDC guide](https://docs.streamlit.io/develop/concepts/connections/authentication)
if you need more detail.

1. Create a Supabase project and copy its **Session pooler** connection string
   from **Connect**. The session pooler supports IPv4-only app hosts such as
   Streamlit Community Cloud. Use the database password, URL-encoding any
   reserved characters in it.
2. Create a Google OAuth client. Add
   `https://fitnessbine.streamlit.app/oauth2callback` as an authorized redirect
   URI. For local development, also add
   `http://localhost:8501/oauth2callback`.
3. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` for local
   development. Fill in the Supabase URL, Google client credentials, a long
   random `cookie_secret`, and the verified Google email addresses allowed to
   use the app.
4. In Streamlit Community Cloud, add the same TOML settings under the app's
   **Settings → Secrets**. Set `redirect_uri` to the deployed app URL there.
5. Install dependencies with `pip install -r requirements.txt`.

The app intentionally stops before opening the database if sign-in settings
are missing or the signed-in email is not in the allowlist of verified
accounts.
The Supabase connection and OAuth credentials are server-side secrets; never
commit `.streamlit/secrets.toml` or put credentials in application code. Row
level security is enabled on the app tables without public access policies, so
Supabase's public API roles cannot read those records.

## Import existing local data

The importer reads `data/fitness.db` in read-only mode and leaves that file
untouched. Back up the SQLite file before importing. Configure the Supabase
connection in your local `.streamlit/secrets.toml`, make sure the target
tables are empty, then run this once from the project root:

```bash
python -m src.migrate_database --confirm
```

The explicit `--confirm` flag is required because the command writes your
personal data to Supabase. It refuses to import into non-empty tables. Missing
optional cycle tables in an older SQLite database are reported and skipped.
Review the printed row counts after the import before using the hosted app.

Alternatively, the authenticated app has a **Datenimport** page. Upload the
SQLite file there, confirm the action, and the same empty-target check applies.
The file is processed in memory by the app server and is not written as a
persistent file. Only upload it if you trust the app deployment and its
configured Supabase connection.

The SQLite database is ignored by Git. Keep a separate backup until you have
confirmed that the imported records appear correctly in the private app.
