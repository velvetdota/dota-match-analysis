# dota match analysis (opendota + pandas)
this is a small python data project that pulls your dota 2 match history from the opendota api, calculates winrate + kda, and exports clean csv tables you can open in excel/google sheets.


## what it does
- fetches match history from opendota (includes “significant” + “insignificant” matches to catch turbo)
- builds a `win` column (radiant/dire logic) and a `kda` column (kills+assists / max(1, deaths))
- groups matches by hero and calculates:
  - games played
  - hero winrate (%)
  - average kda
  - a simple “consistency score” = winrate multiplied by games played
- prints a quick summary in the terminal
- exports csv files to an `outputs/` folder

## outputs
after running, you’ll get:
- `outputs/dota_matches.csv` = raw match data pulled from opendota 
- `outputs/hero_stats.csv` = per-hero stats (winrate, avg kda, games played) 
- `outputs/best_heroes.csv` = heroes sorted by consistency score
- `outputs/kda_sorted.csv` = heroes sorted by avg kda
- `outputs/most_played.csv` = heroes sorted by games played 

## requirements
- python 3.10+
- pandas, requests
- you must have public match history enabled in your dota 2 settings.

## how to find your opendota player id (steam32)
open your opendota profile. the number in the url is your id:
`https://www.opendota.com/players/<your_id_here>`

## how to run
# 1 - go to the project folder
cd *PASTE FOLDER PATH HERE*
# 2 - install dependencies
pip install -r requirements.txt
# 3 - run
python dota_matches.py