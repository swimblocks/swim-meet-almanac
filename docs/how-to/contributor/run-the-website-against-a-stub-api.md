# Run the website against a stub API

See the website on your own machine without the almanac service, to try a change to a page.
The stub, [`frontend/scripts/stub_api.mjs`](../../../frontend/scripts/stub_api.mjs), answers
ListMeets from a dozen fictional meets placed around today, so the current season always
has some.

You need Node 24 and a checkout of this repository.

1. Install, in `frontend/`:

   ```sh
   npm ci
   ```

2. Start the stub. It serves on port 4010 and prints each request's filter:

   ```sh
   npm run stub-api
   ```

3. In another terminal, also in `frontend/`, start the site against it:

   ```sh
   ALMANAC_API_URL=http://localhost:4010 ALMANAC_ID_TOKEN=stub npm run dev
   ```

   The stub checks no token, but the site needs one to skip asking the Google metadata
   server for it.

4. Open <http://localhost:3000>. Pages rebuild as you change them.

To see the error page, stop the stub and reload. To try other meets, edit `MEETS` in the
stub; restart it to pick up the change. Keep them fictional.

The stub reads only the filter shapes the site writes today. If you change a filter in
`lib/filters.ts`, change the stub to match. The pages' tests use their own fake API,
`tests/fake_api.ts`.

To run the production build instead of `npm run dev`: `npm run build`, then `npm start` with
the same variables.
