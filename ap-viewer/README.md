# AP viewer

An interactive Graffoo view of the application profile, by module, with its competency questions
and SHACL shapes. Online: <https://cringwald.codeberg.page/scilex-lpwc-ap/>.

The page is static (`index.html`, `viewer.css`, `viewer.js`, no dependency, no network call) and
also opens from disk. Its data is generated from an iteration:

    python scripts/ap_viewer.py [iterations/iterN]    # writes data.js and data.json
    bash scripts/pages_publish.sh                      # pushes this folder to the `pages` branch

Codeberg Pages serves the `pages` branch of the repository at the address above.
