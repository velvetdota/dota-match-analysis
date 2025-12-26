import requests
import pandas as pd 
import os
import sys


def main():
    # make a folder to export to
    os.makedirs("outputs", exist_ok=True)

    # getting account data + turbo matches
    account_id = int(input("enter your steam32/account id: ").strip())
    url = f"https://api.opendota.com/api/players/{account_id}/matches"
    matches_sig = requests.get(url, timeout=30).json()
    matches_insig = requests.get(url, params={"significant": 0}, timeout=30).json()
    df = pd.DataFrame(matches_sig + matches_insig).drop_duplicates("match_id")
    df.to_csv("outputs/dota_matches.csv", index=False)

    # grabbing hero names from opendota
    heroes = requests.get("https://api.opendota.com/api/heroes", timeout=30).json()
    heroes_df = pd.DataFrame(heroes)[["id","localized_name"]]
    heroes_df = heroes_df.rename(columns={"id": "hero_id", "localized_name": "hero_name"})

    # add win column, since opendota didn't do it automatically
    # player_slot < 128 = radiant (bottom side)
    # player_slot >= 128 = dire (top side)
    # win = playing as radiant AND radiant won
    df["win"] = (
        ((df["player_slot"] < 128) & (df["radiant_win"] == True)) |
        ((df["player_slot"] >= 128) & (df["radiant_win"] == False))
    )

    # turning winrate into a percentage for readability
    overall_winrate = df["win"].mean() * 100

    # get kda (kills, deaths, and assists)
    # clip deaths at 1 because you can't divide by 0
    df["kda"] = (df["kills"] + df["assists"]) / df["deaths"].clip(lower=1)

    # individual stats for each hero
    hero_stats = df.groupby("hero_id").agg(
        games_played = ("win", "count"),
        hero_winrate = ("win", "mean"),
        avg_kda = ("kda","mean"),
    ).reset_index()


    # filter out tiny sample sizes
    hero_stats = hero_stats[hero_stats["games_played"] >= 5]

    # sort the tables and turn the winrate into a percentage
    hero_stats["hero_winrate"] *= 100
    hero_stats["avg_kda"] = hero_stats["avg_kda"].round(2)
    hero_stats["hero_winrate"] = hero_stats["hero_winrate"].round(2)
    hero_stats["consistency_score"] = hero_stats["hero_winrate"] * hero_stats["games_played"]
    hero_stats["consistency_score"] = hero_stats["consistency_score"].round(0)

    hero_stats = hero_stats.merge(heroes_df, on="hero_id", how="left")
    hero_stats = hero_stats.sort_values("hero_winrate", ascending=False)
    hero_stats = hero_stats[["hero_name", "games_played", "hero_winrate", "avg_kda", "consistency_score"]]
    kda_sorted = hero_stats.sort_values("avg_kda", ascending=False)
    games_played_sorted = hero_stats.sort_values("games_played", ascending=False)
    best_heroes = hero_stats.sort_values("consistency_score",ascending=False)

    # print stats to console (only used for debugging)
    # print("winrate:", round(overall_winrate, 2), "%")
    # print("top 5 heroes: \n", hero_stats.head(5))
    # print("worst 5 heroes: \n", hero_stats.tail(5))
    # print("highest k/d/a heroes: \n", kda_sorted.head(5))
    # print("most played heroes: \n", games_played_sorted.head(5))
    # print("overall best heroes:\n",best_heroes.head(5))

    # output stats to csv files
    hero_stats.to_csv("outputs/hero_stats.csv", index=False)
    best_heroes.to_csv("outputs/best_heroes.csv", index=False)
    kda_sorted.to_csv("outputs/kda_sorted.csv", index=False)
    games_played_sorted.to_csv("outputs/most_played.csv", index=False)
    print("data successfully exported to outputs/")

if __name__ == "__main__":
    main()