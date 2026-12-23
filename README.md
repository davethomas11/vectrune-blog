# vectrune-blog

A Vectrune REST add-on. `GET /blog/posts` returns a JSON object with a
`posts` array. The starter post is defined in [vectrune-blog.rune](vectrune-blog.rune).
There is no database or editing interface yet.

From a sibling REST app directory run
`vectrune deps install ../vectrune-blog`.

Import the package in your REST app with `import "pkg:vectrune-blog/vectrune-blog.rune"`.

Run the smoke test with `vectrune test tests/smoke.test.rune`.

Edit the [usage guide](docs/usage.rune)
and preview it with `vectrune docs/usage.rune -o html > usage.html`.
To publish it, select **GitHub Actions** under **Settings → Pages → Source**.
Push `main` before pushing the first release tag. If the first deployment
doesn't start, open **Actions → Publish usage guide → Run workflow** on
`main`. For a different default branch, update the Pages workflow trigger.

[List this package in the official catalog](https://vectrune.com/artifacts/authoring/).
After the first listing, the generated GitHub workflow can open catalog pull
requests for published releases. Set the `VECTRUNE_CATALOG_TOKEN` secret on
this repository and use a credential that can push to a catalog fork and
open a public pull request. Set `VECTRUNE_CATALOG_FORK` if your fork uses a
different owner or name. Set `VECTRUNE_CATALOG_PROMOTE` to `true` to propose
moving the catalog default to new stable releases.
