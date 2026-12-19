"""MCP-palvelin, joka hakee tietoa docs/-kansion dokumenteista.

MCP-client (esim. OpenCode) käynnistää tämän ohjelman itse, kun se on
määritelty tiedostossa opencode.json. Testaa palvelinta MCP Inspectorilla:

    ./run.sh inspector

Tehtävässä muokataan kohtia, jotka on merkitty MUOKKAA tai TEHTÄVÄ.
"""

from mcp.server.fastmcp import FastMCP

from yhteinen import DOCS_KANSIO, hae_kokoelma

mcp = FastMCP("dokumentit")
col = hae_kokoelma()

# MUOKKAA: kokeile toista arvoa (esim. 1 tai 6) ja kerro raportissa, mitä muuttui.
HAKUTULOKSIA = 5


@mcp.tool()
def hae_dokumenteista(kysymys: str) -> list[dict]:
    # MUOKKAA: kirjoita alla oleva kuvaus uudelleen omalle aiheellesi.
    # Kielimalli lukee tämän kuvauksen ja päättää sen perusteella,
    # milloin työkalua kannattaa käyttää.
    """Hakee tietoa frisbeegolfista (disc golf): pelin säännöistä,
    heittojärjestyksestä, puttaamisesta, pisteenlaskusta (par, birdie, bogi),
    OB-alueista ja rangaistusheitoista, kiekkotyypeistä ja lentonumeroista,
    radan käyttäytymissäännöistä, aloittelijan heittovinkeistä sekä
    Kallioniemen frisbeegolfradasta (aukioloajat, pysäköinti, väylät,
    viikkokisat). Käytä tätä aina, kun käyttäjä kysyy frisbeegolfista,
    kiekoista tai Kallioniemen radasta, myös englanniksi tai puhekielellä.
    Parametri kysymys on hakulause, esim. "mitä tapahtuu kun kiekko menee OB".
    Palauttaa osuvimmat tekstikohdat ja niiden lähdetiedostot."""
    r = col.query(query_texts=[kysymys], n_results=HAKUTULOKSIA)
    return [
        {"teksti": teksti, "lähde": meta["source"], "etäisyys": round(etaisyys, 3)}
        for teksti, meta, etaisyys in zip(
            r["documents"][0], r["metadatas"][0], r["distances"][0]
        )
    ]


# TEHTÄVÄ: toteuta työkalu, joka palauttaa listan dokumenttien nimistä.
@mcp.tool()
def listaa_dokumentit() -> list[str]:
    """Palauttaa listan kaikista dokumenteista, joista hae_dokumenteista-
    työkalu hakee. Käytä, kun käyttäjä kysyy, mitä tietoa tai mitä
    dokumentteja on käytettävissä."""
    metat = col.get(include=["metadatas"])["metadatas"]
    return sorted({meta["source"] for meta in metat})


# Lisätehtävä: kolmas työkalu, joka palauttaa yhden dokumentin kokonaan.
@mcp.tool()
def lue_dokumentti(nimi: str) -> str:
    """Palauttaa yhden dokumentin koko tekstin. Käytä, kun hakutuloksen
    tekstikohta ei riitä vastaukseen ja tarvitset koko dokumentin
    asiayhteyden. Parametri nimi on tiedoston nimi sellaisena kuin
    listaa_dokumentit tai hae_dokumenteista sen palauttaa, esim. "kiekot.md"."""
    # Sallitaan vain Chromaan tallennetut tiedostot, jotta nimellä ei voi
    # lukea muita tiedostoja (esim. "../yhteinen.py").
    if nimi not in listaa_dokumentit():
        return f"Dokumenttia {nimi!r} ei löytynyt. Tarkista nimi listaa_dokumentit-työkalulla."
    return (DOCS_KANSIO / nimi).read_text(encoding="utf-8")


if __name__ == "__main__":
    mcp.run()
