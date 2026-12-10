# Spider Bot wiring guide

![Wiring diagram](docs/images/wiring.png)

## Before you start

- **Battery off and USB unplugged** the whole time you wire.
- You need: the XIAO ESP32-S3 Sense (camera and SD card already fitted), the PCA9685
  board, eight 360° servos, the PiSugar S Plus, jumper wires, and a **1000 µF
  capacitor** rated 10 V or more (recommended, see step 3).
- Wire colours below are a suggestion. Red is 5 V, black is ground. Stick to them and
  mistakes are easy to spot.

## The connections

| From | To | Wire | What it does |
|---|---|---|---|
| XIAO **D4** (GPIO5) | PCA9685 **SDA** | blue | I2C data |
| XIAO **D5** (GPIO6) | PCA9685 **SCL** | green | I2C clock |
| XIAO **3V3** | PCA9685 **VCC** | orange | powers the PCA9685's chip (logic) |
| XIAO **GND** | PCA9685 **GND** | black | shared ground |
| PiSugar **5V out** | PCA9685 **V+** (screw terminal) | red | powers the servos |
| PiSugar **GND** | PCA9685 **GND** (screw terminal) | black | servo ground |
| PiSugar **5V out** | XIAO **5V** | red | powers the XIAO |
| PiSugar **GND** | XIAO **GND** | black | shared ground |

## Step by step

1. **XIAO to PCA9685, the four signal and logic wires.** D4 to SDA, D5 to SCL, 3V3 to
   VCC, GND to GND, on the PCA9685's 6-pin header (the side marked GND, OE, SCL, SDA,
   VCC, V+). Leave OE unconnected, and **don't** connect the header's V+ pin to the XIAO.
   **Check:** VCC goes to **3V3**, not 5V. That keeps the I2C lines at 3.3 V, which the
   XIAO needs.

2. **Servos onto the PCA9685, channels 0 to 7.** Each servo plug goes on one channel's
   3-pin header: **yellow (or orange) to PWM, red to V+, brown (or black) to GND**. The
   rows are labelled on the board. Check the colours against the labels before
   pushing each plug on.

   | Channel | Leg | | Channel | Leg |
   |---|---|---|---|---|
   | 0 | L1, left front | | 4 | R1, right front |
   | 1 | L2, left 2nd | | 5 | R2, right 2nd |
   | 2 | L3, left 3rd | | 6 | R3, right 3rd |
   | 3 | L4, left back | | 7 | R4, right back |

   Front is the camera end. If a leg ends up on a different channel, it's fixed in
   software: change its side and position under "Tune speed and wiring" on that leg's
   card.

3. **The capacitor (recommended).** Put the 1000 µF capacitor across the PCA9685's V+
   and GND, at the screw terminal or the empty capacitor spot on the board. The
   **longer leg (+) goes to V+**, and the leg next to the stripe (−) goes to GND. It
   covers the current spikes when several servos start at once, which can otherwise
   reset the XIAO. **An electrolytic capacitor fitted backwards can burst.**

4. **Power from the PiSugar S Plus.** Run red from its 5 V output to the PCA9685's **V+
   screw terminal**, and black from its GND to the **GND screw terminal** next to it.
   Then a second pair: red from the PiSugar 5 V to the XIAO's **5V** pin, black to the
   XIAO's **GND**. Check the PiSugar board's own labels for which pins are 5 V and GND
   before connecting; don't go by position alone.

5. **Check before switching on.** With everything still off:
   - every ground (XIAO, PCA9685 header, PCA9685 terminal, PiSugar) is connected together;
   - nothing 5 V touches a 3V3 pin or an I2C pin;
   - no bare wire ends touch each other.

   With a multimeter, if you have one: no continuity between 5 V and GND.

6. **First power-up.** Switch the PiSugar on. The PCA9685's power LED should light, and
   the robot's Wi-Fi network, SPIDER-BOT, should appear within about ten seconds. The
   servos should **stay still**: nothing turns until you ask it to from the page. If one
   creeps, that's its stop pulse, which you set under that leg's "Tune and wiring".

## Two cautions

- **Don't plug the XIAO into a computer by USB while the PiSugar is powering its 5V
  pin.** Two supplies on one pin can push current back into the computer or the
  battery board. To load code, switch the PiSugar off (or unplug its lead to the XIAO's
  5V pin) first.
- **Weigh the robot once it's built.** The PiSugar S Plus and its 5000 mAh battery are
  heavy for eight small servos. Mount the battery low and near the middle.

## After wiring

Load the code (see README.md), join SPIDER-BOT, open the page and open the servo
settings (slider icon). With the robot lifted off the table, tap each leg on the leg map
and nudge it with the arrows to check it turns, and turns the right way.
