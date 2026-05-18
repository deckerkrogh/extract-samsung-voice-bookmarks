Extract bookmarks from Samsung voice recorder files.

Bookmarks are stored inside of the .m4a audio files.

To extract them:
```
python3 extract_samsung_bookmarks audio_file.m4a
```

Or if you are in a directory with multiple files:
```
python3 extract_samsung_bookmarks *
```

If running more than one file, a json will be generated with all bookmarks and
their timestamp.
