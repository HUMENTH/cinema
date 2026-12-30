# Cinema (Frappe app)

Tested against: source of frappe v16.68.0 (read only, not run on a bench).
Needs: Python 3.14, Node 24.

## Install
    bench get-app /path/to/cinema
    bench --site SITE install-app cinema
    bench build --app cinema
    bench --site SITE execute cinema.setup.add_family
    bench --site SITE set-password papa@shivamdynamics.com      # repeat for each member
    bench --site SITE set-config tmdb_key YOUR_TMDB_KEY
    bench --site SITE enable-scheduler
Open https://SITE/cinema

## Import existing data (run add_family first)
Copy /opt/stacks/cinema/data/cinema.db to a path the bench can read, then:
    bench --site SITE execute cinema.importer.run --kwargs "{'path': '/path/cinema.db'}"

## Rules
Members read everything, but can add/change/delete only their own log, watchlist, review and suggestion.
Data: TMDB (personal, non-commercial use) and Wikidata. Do not feed TMDB data to AI tools.

## Users and homepage
- Create each user in Desk and give the role "Cinema Member". Members can change only their own entries.
- Homepage is a normal setting: Website Settings > Home Page (currently "cinema").
