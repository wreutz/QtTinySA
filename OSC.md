# OSC remote control

QtTinySA can be controlled over [Open Sound Control](https://opensoundcontrol.stanford.edu/) (UDP).
It is off by default. Turn it on by giving a port on the command line:

```
python QtTinySA.py --osc-port 9000
```

| Option | Default | Meaning |
|---|---|---|
| `--osc-port N` | off | UDP port to listen on |
| `--osc-host ADDR` | `127.0.0.1` | address to listen on; use `0.0.0.0` to accept messages from other machines (phone, tablet, ...) |
| `--osc-reply-port N` | sender's port | UDP port that replies (`/tinysa/status`) are sent to |

Needs `pip install python-osc`.

## Messages

Frequencies are in **MHz** and RBW in **kHz**, the same units as the GUI.
Numbers may be sent as int32, float32 or float64; float64 is best for frequencies above about 1 GHz.
Replies send numbers with decimals as float64.
Changing a setting while the sweep is running restarts the sweep with the new setting, just like the GUI.

| Address | Arguments | Action |
|---|---|---|
| `/tinysa/run` | none, or `1`/`0` | start the sweep (`0` stops it) |
| `/tinysa/stop` | | stop the sweep |
| `/tinysa/toggle` | | start/stop, like the Run button |
| `/tinysa/freq/range` | start, stop | set start and stop frequency |
| `/tinysa/freq/start` | start | set start frequency |
| `/tinysa/freq/stop` | stop | set stop frequency |
| `/tinysa/freq/centrespan` (or `centerspan`) | centre, span | set centre frequency and span |
| `/tinysa/freq/centre` (or `center`) | centre | set centre frequency |
| `/tinysa/freq/span` | span | set span |
| `/tinysa/rbw` | kHz or `"auto"` | resolution bandwidth; snapped to the nearest value the TinySA offers |
| `/tinysa/points` | number or `"auto"` | number of sweep points |
| `/tinysa/status` | | replies with `/tinysa/status connected running start stop centre span rbw points` |

## Bitfocus Companion

There is a Companion module with ready-made buttons (bands, RBW, span, run/stop): [companion-module-qttinysa](https://github.com/wreutz/companion-module-qttinysa).

## Example (Python)

```python
from pythonosc.udp_client import SimpleUDPClient
c = SimpleUDPClient('127.0.0.1', 9000)
c.send_message('/tinysa/freq/range', [88.0, 108.0])
c.send_message('/tinysa/rbw', 30.0)
c.send_message('/tinysa/run', [])
```
