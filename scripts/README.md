# How the city is made

The banner of [my profile](https://github.com/jramiresbrito) is drawn from public data by `city.py`, which has no dependencies.

- **The buildings:** one for each week of my last year on GitHub, read from the calendar that every visitor sees. A busier week is taller, and each lit floor at the top is a day with work on it.
- **The light board:** the titles of my newest articles, read from the RSS feed of [joaoramires.xyz](https://joaoramires.xyz/writing/).
- **The guest tower:** one window for each visitor who asked for one with an issue.
- **The links:** a README runs no code, so the picture is cut into pieces, and each piece is an image with its own link. Every piece exists in a wide shape, by night and by day, and in a phone shape that holds both. The browser picks one.

GitHub Actions draws it again every six hours, and when a visitor asks for a window. If a source does not answer, the last saved data stays.

```bash
python3 scripts/test_city.py        # offline tests
python3 scripts/city.py             # read the data and draw
python3 scripts/city.py --offline   # draw again from the saved data
```

To make your own, change `USER`, `FEED`, `SHOPS` and the words on the sign.
