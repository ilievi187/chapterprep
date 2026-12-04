# ChapterPrep

Prepare a paste-ready list of video chapters from a timestamped text file.
ChapterPrep runs locally and never changes the original file or connects to YouTube.

Requires Python 3.9+. Save one timestamp and one title per line; use `M:SS`
or `H:MM:SS`. Blank lines and lines beginning with `#` are ignored.

```sh
python3 chapterprep.py examples/chapters.txt --duration 4:15
python3 chapterprep.py examples/chapters.txt --duration 4:15 --check
cat examples/chapters.txt | python3 chapterprep.py - --duration 4:15
python3 -m unittest discover -s tests -v
```

Checks a zero start, at least three chapters, strictly increasing timestamps,
and a minimum length of 10 seconds, as described by
[YouTube's chapter guidance](https://support.google.com/youtube/answer/9884579).
Use `--duration` to validate the final chapter; without it that check is skipped
and reported on stderr. Copy only stdout into your video description. This tool
checks formatting, not whether the YouTube account is eligible for chapters.

Exit codes: **0** valid, **1** invalid chapters, **2** input/argument error.

## Support

If this project saves you time, you can [buy me a coffee](https://buymeacoffee.com/aurorauap).

## License

[MIT](LICENSE).
