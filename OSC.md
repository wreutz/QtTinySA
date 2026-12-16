# OSC remote control

QtTinySA can be controlled over [Open Sound Control](https://opensoundcontrol.stanford.edu/) (UDP).
It is off by default.

## Turning it on

In QtTinySA open **Settings** and use the **OSC Remote Control** section:

| Setting | Default | Meaning |
|---|---|---|
| Enable OSC remote control | off | Starts or stops the OSC server straight away |
| Listen on address | `127.0.0.1` | `127.0.0.1` accepts OSC from this computer only; `0.0.0.0` accepts it from any network (other computers, phones, Bitfocus Companion) |
| OSC port (UDP) | 9000 | Port to listen on |
| Reply port | 0 | Port that `/tinysa/status` replies go to; 0 sends them back to the port the request came from |

Changes take effect immediately and are remembered (in `QtTinySA.conf`, next to the settings database).
The line below the settings shows whether OSC is listening, or why it could not start (for example, the port is already in use).

### Command line

The same settings can be given on the command line. They override the saved settings for that run, and `--osc-port` also turns OSC on:

```
python QtTinySA.py --osc-port 9000 --osc-host 0.0.0.0
```

| Option | Meaning |
|---|---|
| `--osc-port N` | Turn OSC on, listening on UDP port N |
| `--osc-host ADDR` | Address to listen on |
| `--osc-reply-port N` | Port that replies are sent to |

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
