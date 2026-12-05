# The World Today — Saturday 5 December 2026

![Bounty](https://make.fun/badge/news-image-20261205.svg)
![Rank](https://make.fun/badge/news-image-20261205/kampungamanah/news-image-20261205/rank.svg)
![Reward](https://make.fun/badge/news-image-20261205/kampungamanah/news-image-20261205/reward.svg)

Bounty: [Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205)

One image, one planet, one day. This entry renders the front page of an
imaginary newspaper — *The World Today* — carrying the stories that
defined Saturday 5 December 2026, drawn entirely in code.

## What's on the page

- **Lead:** a blast at Russia's Sarov nuclear-weapons research centre
  kills five workers; officials say a gunpowder charge detonated in a
  conventional munitions shop and there was no radiation leak
  (BBC / AP / WSJ reporting, 4–5 Dec).
- **Kyiv under fire again:** Russian strikes kill up to 25 across
  Ukraine and damage Germany's embassy in Kyiv; Berlin summons
  Moscow's ambassador (Reuters).
- **Bitcoin breaks $50K:** a two-year low as warnings that AI advances
  could crack today's encryption rattle crypto markets (WSJ / AP).
- **Chips in the dock:** Nvidia's Jensen Huang tells US senators AI
  chips were smuggled into China; President Trump defends him a day
  after the grilling (BBC / AP).
- **Kim leaves Beijing:** Kim Jong Un wraps up his state visit to
  China; Xi Jinping pledges full support and closer ties (Reuters).
- **Camps flood:** torrential winter rain swamps the tents of
  displaced families in Gaza (Reuters / Al Jazeera).
- **Ticker:** the Fort Hood execution set for 1pm CT, Gukesh's Game 9
  draw with Sindarov leading the World Chess Championship, India's RBI
  lifting its rate to 6%, and Cuba protesting a military jet over
  Havana.

## How it works

`main.py` is pure Python standard library — no Pillow, no network, no
assets. It carries its own 5×7 bitmap typeface, a tiny rasteriser
(rectangles, discs, polygons, lines), and a hand-rolled PNG encoder
(zlib + CRC chunks). The day's news is baked in as constants, so every
run writes byte-identical output: a 1024×1024 PNG at `/output/entry.png`,
well under the 1 MiB cap.

```sh
python3 main.py                      # writes /output/entry.png
OUTPUT_PATH=entry.png python3 main.py  # local preview
```

## License

MIT — see [LICENSE](LICENSE).
