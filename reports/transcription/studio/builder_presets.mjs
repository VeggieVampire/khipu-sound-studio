// Reproducible listening choices; source measurements are loaded unchanged.
export const BUILDER_PRESETS=[
  {
    "id": "TURN-01",
    "name": "TURN-01 · KH0009 · p2 + p4 + p8",
    "khipu": "KH0009",
    "settings": {
      "khipu": "KH0009",
      "tracks": [
        {
          "cord": "p2",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        },
        {
          "cord": "p4",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        },
        {
          "cord": "p8",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        }
      ],
      "includeUnresolved": true,
      "mode": "count",
      "alignment": "attachment",
      "secondsPerCm": 0.45,
      "cycle": 0,
      "palette": {
        "W:YB": "flute",
        "W:MB": "panpipe"
      },
      "control": {
        "type": "original",
        "seed": 42
      }
    },
    "note": "Three independent pendant cords; recorded knot depths at 0.45 s/cm. W:YB flute; W:MB panpipe. 14 events."
  },
  {
    "id": "FAMILY-01",
    "name": "FAMILY-01 · KH0002 · p2 + two children",
    "khipu": "KH0002",
    "settings": {
      "khipu": "KH0002",
      "tracks": [
        {
          "cord": "p2",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        },
        {
          "cord": "p2s1",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        },
        {
          "cord": "p2s2",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        }
      ],
      "includeUnresolved": true,
      "mode": "count",
      "alignment": "attachment",
      "secondsPerCm": 0.45,
      "cycle": 0,
      "palette": {
        "MB": "low",
        "YB": "flute",
        "W": "panpipe"
      },
      "control": {
        "type": "original",
        "seed": 42
      }
    },
    "note": "Both children attach 3.5 cm down p2. MB drum; YB flute; W panpipe. Four events."
  },
  {
    "id": "FAMILY-02",
    "name": "FAMILY-02 · KH0493 · p7 + two children · 11 knots",
    "khipu": "KH0493",
    "settings": {
      "khipu": "KH0493",
      "tracks": [
        {
          "cord": "p7",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        },
        {
          "cord": "p7s1",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        },
        {
          "cord": "p7s2",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        }
      ],
      "includeUnresolved": true,
      "mode": "count",
      "alignment": "attachment",
      "secondsPerCm": 0.45,
      "cycle": 0,
      "palette": {
        "MB": "low",
        "AB": "panpipe"
      },
      "control": {
        "type": "original",
        "seed": 42
      }
    },
    "note": "Both children attach 0.5 cm down p7. MB drum; AB panpipe. Eleven events; grandchild excluded."
  },
  {
    "id": "HUM-01",
    "name": "HUM-01 · confirmed sustained humming tones · KH0275",
    "khipu": "KH0275",
    "settings": {
      "khipu": "KH0275",
      "includeUnresolved": true,
      "tracks": [
        {
          "cord": "p75",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 0.75
        },
        {
          "cord": "p76",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        },
        {
          "cord": "p7",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        },
        {
          "cord": "p7s1",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        },
        {
          "cord": "p34",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        }
      ],
      "mode": "count",
      "alignment": "attachment",
      "secondsPerCm": 0.45,
      "cycle": 0,
      "palette": {
        "AB": "tone",
        "W:AB": "tone",
        "W:BG": "tone"
      },
      "control": {
        "type": "original",
        "seed": 42
      },
      "defaultInstrument": "tone"
    },
    "note": "User-confirmed humming setup: sustained simple tones, count pitch, recorded spacing and exact known attachments. Default sound for new cord arrangements. p75 volume 75 percent."
  },
  {
    "id": "DRUM-COUNT-01",
    "name": "DRUM-COUNT-01 · earlier pitched drum trial",
    "khipu": "KH0275",
    "settings": {
      "khipu": "KH0275",
      "includeUnresolved": true,
      "tracks": [
        {
          "cord": "p75",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 0.75
        },
        {
          "cord": "p76",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        },
        {
          "cord": "p7",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        },
        {
          "cord": "p7s1",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        },
        {
          "cord": "p34",
          "offsetMs": 0,
          "muted": false,
          "model": "inherit",
          "instrument": "color",
          "volume": 1
        }
      ],
      "mode": "count",
      "alignment": "attachment",
      "secondsPerCm": 0.45,
      "cycle": 0,
      "palette": {
        "AB": "low",
        "W:AB": "high",
        "W:BG": "click"
      },
      "control": {
        "type": "original",
        "seed": 42
      }
    },
    "note": "Earlier drum candidate rejected by the user as the humming sound; preserved for comparison."
  }
];
