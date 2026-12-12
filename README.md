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

Sivu on yömetsän tumma, koska päätapahtuma on Pimiä. Meripihka on polku: sillä merkitään linkin teksti, valittu valikkokohta, valikon hover ja kuluvan vuoden otsikko arkistossa. Otsikot ovat havunvihreät, jotta ne erottuvat lämpimästä leipätekstistä.

Sävyt ovat `src/styles/site.css` -tiedoston muuttujissa. Liukuvärejä ei ole.

| | | |
|---|---|---|
| **Tekstin tausta** | `#181d18` | Yö, hieman syvempi vihertävä tausta |
| **Palkki** | `#0d100d` | Ylä- ja alapalkki, sama yö syvempänä |
| **Viiva** | `#282e28` | Ylä- ja alapalkin erotin |
| **Teksti** | `#e6e2d8` | Lämmin valkoinen, leipäteksti ja sivuston nimi |
| **Himmeä teksti** | `#959992` | Lainaukset, päivämäärät, alapalkin selite ja valikko levossa |
| **Havu** | `#a8cfc0` | Otsikot. Murrettu vihreä, vastapari lampulle |
| **Lamppu** | `#e5a352` | Linkit, valittu sivu, tämän vuoden kisa ja valikon hover |
| **Lamppu, hover** | `#f4c686` | Kirkkaampi meripihka |
| **Heijaste** | `#8ba7b8` | Ikonit. Hoverissa `#c8dfed` |
