# suuretseikkailijat.github.io

[Suuretseikkailijat.com](https://suuretseikkailijat.com) – verkkosivut. Esikatselu julkaistaan osoitteessa [suuretseikkailijat.github.io](https://suuretseikkailijat.github.io), kunnes domainin DNS osoitetaan GitHub Pagesiin.

Sisältö on tuotu WordPressistä ja Oulu Rogaa -blogista. Kaikki julkaistut kirjoitukset ja sivut ovat tallella, samoin artikkelien kuvat. Kommentteja ei tuotu. Etusivu ei esittele vuoden 2026 kisoja tulevina: ne on pidetty, ja vuoden 2027 tapahtumat ovat vielä auki.

| | |
|---|---|
| **Kehys** | [Astro](https://astro.build/) 5 |
| **Julkaisu** | GitHub Actions → GitHub Pages |
| **Tuonti** | `npm run import` hakee tekstit ja kuvat WordPressistä uudelleen |

Vanhat osoitteet, kuten `/2026/06/02/pimia-2026/`, ohjaavat arkiston vastaavalle sivulle.

## Värit

Sivu on yömetsän tumma, koska päätapahtuma on Pimiä. Meripihka on polku: sillä merkitään linkin teksti, valittu valikkokohta ja kuluvan vuoden otsikko arkistossa. Muut osat eivät käytä samaa lamppua, jotta linkki erottuu otsikosta, valikosta ja ikonista.

Sävyt ovat `src/styles/site.css` -tiedoston muuttujissa. Liukuvärejä ei ole.

| | | |
|---|---|---|
| **Tekstin tausta** | `#1c211b` | Yö, hieman palkkia vaaleampi, jotta teksti erottuu |
| **Palkki** | `#0e110d` | Ylä- ja alapalkki. Sama yö, syvempi |
| **Teksti** | `#e6e2d8` | Lämmin valkoinen, leipäteksti ja sivuston nimi |
| **Himmeä teksti** | `#9a958a` | Lainaukset, päivämäärät, alapalkin selite |
| **Viiva** | `#2c312b` | Ylä- ja alapalkin erotin |
| **Lamppu** | `#e0a15a` | Linkin teksti, valittu sivu, tämän vuoden kisa |
| **Lamppu, hover** | `#f0c48a` | Sama meripihka vaaleampana |
| **Kuutamo** | `#d5e4ee` | Otsikot. Viileä, jotta ne nousevat lämpimästä tekstistä |
| **Sammal** | `#c5d0b4` | Valikko levossa. Hover ja valittu sivu vaihtuvat lampuksi |
| **Heijaste** | `#9ebfd4` | Ikonit. Hoverissa `#d5e6f0` |
