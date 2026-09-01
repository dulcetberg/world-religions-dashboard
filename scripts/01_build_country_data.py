import duckdb
import geopandas as gpd
import json

con = duckdb.connect()

# --- real Pew/Our World in Data religious composition by country, 2010 & 2020 ---
con.execute("""
    CREATE TABLE religion AS
    SELECT
        Entity AS country,
        Code AS iso3,
        Year AS year,
        Christians AS pct_christian,
        Jews AS pct_jewish,
        Muslims AS pct_muslim,
        Hindus AS pct_hindu,
        Buddhists AS pct_buddhist,
        Other AS pct_other,
        "No religion" AS pct_unaffiliated
    FROM read_csv_auto('data/owid_religion_raw.csv')
    WHERE Code IS NOT NULL AND Code != ''
""")

print("religion rows:", con.execute("SELECT COUNT(*) FROM religion").fetchone()[0])

# dominant category per country-year, computed in SQL
con.execute("""
    CREATE TABLE dominant AS
    SELECT country, iso3, year,
        pct_christian, pct_muslim, pct_hindu, pct_buddhist, pct_jewish, pct_other, pct_unaffiliated,
        CASE GREATEST(pct_christian, pct_muslim, pct_hindu, pct_buddhist, pct_jewish, pct_other, pct_unaffiliated)
            WHEN pct_christian THEN 'Christian'
            WHEN pct_muslim THEN 'Muslim'
            WHEN pct_hindu THEN 'Hindu'
            WHEN pct_buddhist THEN 'Buddhist'
            WHEN pct_jewish THEN 'Jewish'
            WHEN pct_unaffiliated THEN 'Unaffiliated'
            ELSE 'Other/Folk'
        END AS dominant_religion
    FROM religion
""")

df = con.execute("SELECT * FROM dominant").df()
print(df.groupby(['year', 'dominant_religion']).size())

# --- real Natural Earth country geometry ---
world = gpd.read_file("data/ne_countries/ne_110m_admin_0_countries.shp")
world = world[["NAME", "ISO_A3", "geometry"]].rename(columns={"NAME": "name", "ISO_A3": "iso3"})
world["geometry"] = world.geometry.simplify(0.02, preserve_topology=True)

# join 2010 and 2020 separately, pivot into one row per country with both years' data
d2010 = df[df.year == 2010].drop(columns=["year"]).add_suffix("_2010").rename(columns={"iso3_2010": "iso3", "country_2010": "country"})
d2020 = df[df.year == 2020].drop(columns=["year"]).add_suffix("_2020").rename(columns={"iso3_2020": "iso3", "country_2020": "country"})
merged = d2010.merge(d2020.drop(columns=["country"]), on="iso3", how="outer")

geo_merged = world.merge(merged, on="iso3", how="inner")
print("countries with geometry + data:", len(geo_merged), "/", len(world))
missing = set(world.iso3) - set(merged.iso3)
print("countries missing religion data:", sorted(missing))

geo_merged.to_file("data/countries_religion.geojson", driver="GeoJSON")
print("saved data/countries_religion.geojson")
