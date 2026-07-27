---
title: "An air filter pressure loss model for fan energy calculation in air handling units"
authors:
  - Mingsheng Liu
  - David E. Claridge
  - Song Deng
year: 2003
journal: International Journal of Energy Research
volume: 27
pages: 589-600
doi: 10.1002/er.897
tags:
  - HVAC
  - filtry-powietrza
  - energia-wentylatora
  - symulacja-energetyczna-budynkow
  - model-spadku-cisnienia
source: "[[liu2003.pdf]]"
---

# Model spadku ciśnienia na filtrze powietrza do obliczeń energii wentylatora w centralach wentylacyjnych

> [!cite]
> Liu, M., Claridge, D. E., & Deng, S. (2003). An air filter pressure loss model for fan
> energy calculation in air handling units. *International Journal of Energy Research*,
> 27, 589–600. https://doi.org/10.1002/er.897

Załącznik: [[liu2003.pdf]]

## Streszczenie

Filtry powietrza odpowiadają za 10–70% całkowitego zużycia energii przez wentylator w
centralach wentylacyjnych (AHU), ale dotychczasowe metody zwykle szacują to zużycie na
podstawie *średniego* przepływu powietrza i *średniego* spadku ciśnienia na filtrze — co jest
niedokładne, ponieważ spadek ciśnienia zmienia się nieliniowo wraz z przepływem, a opór
filtra rośnie wraz z gromadzeniem się zanieczyszczeń. Autorzy proponują i weryfikują
eksperymentalnie nowy model spadku ciśnienia na filtrze, który przewiduje spadek ciśnienia
zarówno przy stałym, jak i zmiennym przepływie powietrza, nadający się do godzinowej
symulacji energetycznej budynku na poziomie centrali wentylacyjnej.

## Motywacja

- Wcześniejsze modele (Gunn i McDonough 1980; Raber 1982; Rivers 1990) traktowały spadek
  ciśnienia jako sumę strat lokalnych i strat na filtrze, zakładając przepływ laminarny przez
  medium filtracyjne — ale tylko dla warunków *czystego filtra*.
- Rivers i Murphy (1996, ASHRAE RP-675) argumentowali, że wiarygodny model musi uwzględniać:
  skuteczność wychwytywania cząstek w funkcji przepływu, zmiany skuteczności wraz z
  gromadzeniem się pyłu, charakter zmian oporu wraz z gromadzeniem się pyłu, sezonowe
  charakterystyki pyłu zewnętrznego/wewnętrznego, udział powietrza zewnętrznego/recyrkulowanego,
  pożądaną jakość powietrza wewnętrznego oraz żywotność eksploatacyjną filtra — a dodatkowo
  systemy VAV wprowadzają większą złożoność.
- Przed tą publikacją nie istniał wiarygodny model spadku ciśnienia na filtrze nadający się do
  symulacji. Artykuł dotyczy wyłącznie *spadku ciśnienia* (nie skuteczności filtracji).

## Model — założenia

1. **(a)** Spadek ciśnienia jest skorelowany z prędkością powietrza wg zależności potęgowej,
   dla ustalonego poziomu nagromadzonego pyłu (efektywna powierzchnia przepływu `A`):
   `Δp = b (m/A)^n`
2. **(b)** Wykładnik potęgowy `n` jest niezależny od poziomu nagromadzonego pyłu.
3. **(c)** Efektywna powierzchnia przepływu filtra maleje wykładniczo wraz z nagromadzonym
   pyłem `G`:
   `A/A0 = e^(-cG)`
4. **(d)** Ilość nagromadzonego pyłu jest proporcjonalna do czasu pracy od wymiany filtra.

## Kluczowe równania

- Spadek ciśnienia (łącząc powyższe założenia), w postaci bezwymiarowej:
  `Δp/Δp0 = ṁ^n · e^(n·a·t̂)`
  gdzie `a = (1/n)·ln(Δpe/Δp0)`, `ṁ = m/m0` (bezwymiarowy przepływ), `t̂` = czas bezwymiarowy.
- Stosunek efektywnej powierzchni przepływu na podstawie danych pomiarowych:
  `A/A0 = (m/m0)·(Δp0/Δp)^(1/n)`
- Dane wejściowe potrzebne do modelu: współczynnik spadku ciśnienia `n` (z pomiaru
  charakterystyki przepływ–ciśnienie lub z danych producenta), początkowy/projektowy spadek
  ciśnienia `Δp0` przy przepływie projektowym oraz końcowy spadek ciśnienia `Δpe` przy
  planowanej wymianie filtra. Pomiar terenowy nie jest potrzebny, jeśli producent poda `n`,
  przepływ projektowy i początkowy spadek ciśnienia.

## Weryfikacja eksperymentalna

- Dane: 31 pełnowymiarowych filtrów z projektu ASHRAE RP-675 (Rivers i Murphy, 1996); filtr
  nr 30 (typu elektronicznego/jonizator) wykluczono, bo model do niego nie ma zastosowania →
  wykorzystano 30 filtrów.
- Testy dla każdego filtra: pomiar charakterystyki przy czystym filtrze, pomiar przy filtrze
  końcowym/obciążonym pyłem oraz atmosferyczny test skuteczności metodą dust-spot (DSE) wg
  ASHRAE 52.1.
- **Weryfikacja założenia (a):** regresja potęgowa vs. regresja wielomianowa 2. stopnia dla
  danych początkowej charakterystyki. R² dla regresji potęgowej mieściło się w zakresie
  0,971–1,000 (wobec 0,865–1,000 dla wielomianowej) — regresja potęgowa dopasowuje się
  równie dobrze lub lepiej w 19 z 30 przypadków, co potwierdza jej trafność jako prostszej
  formy.
- **Weryfikacja założenia (b):** porównano współczynnik `n` między filtrem czystym a
  obciążonym — różnice były niewielkie i zbliżone do rozkładu normalnego (wyższy w 13
  przypadkach, niższy w 16), co jest zgodne z niepewnością pomiarową → `n` jest w praktyce
  niezależny od nagromadzenia pyłu.
- **Weryfikacja założenia (c):** regresja wykładnicza `A/A0` względem dawki pyłu `G` — R² od
  0,801 do 0,998 dla różnych filtrów (współczynnik `c` w zakresie ok. −0,48 do −1,62, średnio
  ≈ −1,468). Słabe dopasowanie dla filtrów 17, 18, 31, prawdopodobnie z powodu błędu pomiaru.
- Ogólny błąd regresji: <10% przy spadku ciśnienia >100 Pa; do 21% przy spadku ciśnienia
  <100 Pa (im mniejszy Δp, tym większy błąd względny). Tylko 4 z 275 pomiarów wykroczyły
  poza szacowane pasmo błędu pomiarowego.
- **Założenie (d)** nie zostało zweryfikowane bezpośrednio eksperymentalnie, ale uznano je za
  uzasadnione przy w miarę stałym poborze powietrza zewnętrznego i stałej produkcji pyłu w
  powietrzu recyrkulowanym.

## Wnioski

- Opracowano kompleksowy model spadku ciśnienia na filtrze, który wykazuje wysoką zgodność z
  danymi eksperymentalnymi dla 30 typów filtrów.
- Aby zastosować model, należy przeprowadzić wstępny test charakterystyki (spadek ciśnienia
  vs. przepływ), aby wyznaczyć współczynnik spadku ciśnienia `n` oraz początkowy spadek
  ciśnienia przy przepływie projektowym.
- Założenie, że nagromadzony pył jest proporcjonalny do czasu od wymiany filtra, wymaga
  dalszych badań.
- Przeznaczenie: implementacja w programach do godzinowej symulacji energetycznej budynków na
  poziomie centrali wentylacyjnej, zarówno dla systemów o stałym, jak i zmiennym przepływie
  powietrza (VAV).

## Nomenklatura

| Symbol | Znaczenie |
|---|---|
| `A` | powierzchnia przepływu (m² lub ft²) |
| `G` | poziom nagromadzonego pyłu |
| `Δp` | różnica ciśnień (Pa lub cale H₂O) |
| `b, c` | współczynniki regresji |
| `m` | przepływ powietrza (kg/s lub lb/h); `ṁ` = bezwymiarowy przepływ (m/m0) |
| `n` | wykładnik potęgowy (współczynnik spadku ciśnienia) |
| `t̂` | czas bezwymiarowy |
| indeks `0` | start / stan projektowy |
| indeks `e` | koniec / żywotność |

## Powiązane

#HVAC #filtry-powietrza #centrale-wentylacyjne #energia-wentylatora #ASHRAE #symulacja-energetyczna-budynkow

## Moje notatki

-
