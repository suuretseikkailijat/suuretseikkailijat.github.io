# suuretseikkailijat.github.io

[Suuretseikkailijat.com](https://suuretseikkailijat.com) – verkkosivut. Esikatselu julkaistaan osoitteessa [suuretseikkailijat.github.io](https://suuretseikkailijat.github.io), kunnes domainin DNS osoitetaan GitHub Pagesiin.

Sisältö on tuotu WordPressistä ja Oulu Rogaa -blogista. Kaikki julkaistut kirjoitukset ja sivut ovat tallella, samoin artikkelien kuvat. Kommentteja ei tuotu. Etusivu ei esittele vuoden 2026 kisoja tulevina: ne on pidetty, ja vuoden 2027 tapahtumat ovat vielä auki.

| | |
|---|---|
| **Kehys** | [Astro](https://astro.build/) 7 |
| **Julkaisu** | GitHub Actions → GitHub Pages |
| **Tuonti** | `npm run import` hakee tekstit ja kuvat WordPressistä uudelleen |

Vanhat osoitteet, kuten `/2026/06/02/pimia-2026/`, ohjaavat arkiston vastaavalle sivulle.

## Värit

Sivu on yömetsän tumma, koska päätapahtuma on Pimiä. Meripihka on polku: sillä merkitään linkin teksti, valittu valikkokohta ja kuluvan vuoden otsikko arkistossa. Muut osat eivät käytä samaa lamppua, jotta linkki erottuu otsikosta, valikosta ja ikonista.

Sävyt ovat `src/styles/site.css` -tiedoston muuttujissa. Liukuvärejä ei ole.

| | | |
|---|---|---|
| **Tekstin tausta** | `#181d18` | Hieman syvempi vihertävä yö |
| **Palkki** | `#0d100d` | Ylä- ja alapalkki, selkeä rajaus taustaan |
| **Viiva** | `#282e28` | Hienovarainen erotin, sama sävyperhe kuin tausta |
| **Otsikot** | `#eef3f6` | Vaalea, aavistuksen viileä valkoinen |
| **Teksti** | `#c9d1cc` | Viileä harmaavalkoinen, leipäteksti ja sivuston nimi |
| **Himmeä teksti ja valikko** | `#858f88` | Lainaukset, päivämäärät, alapalkin selite ja valikko levossa. Hover ja valittu sivu vaihtuvat lampuksi |
| **Lamppu** | `#e5a352` | Linkin teksti, valittu sivu, tämän vuoden kisa. Ainoa lämmin väri |
| **Lamppu, hover** | `#f4c686` | Kirkkaampi meripihka |
| **Heijaste** | `#7fa6be` | Ikonit. Hoverissa `#c8dfed` |
