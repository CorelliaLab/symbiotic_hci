# Hardware: haptic stick (scaffold)

*Placeholder. The browser prototype stands in for haptics with a visual stick pulse, a panned tone and gamepad rumble. Rumble motors can't push in a direction. That is the gap this folder is for.*

Starting points from the original notes (`media/inspiration/symbiotic-drone-original-notes.pdf`, p. 3):
- Haptic feedback knob: https://youtu.be/ip641WmY4pA
- Modifying hobby servos: https://youtu.be/ECLrLupFW10

Questions to answer here later:
1. Directional cue on a 2-axis gimbal: a small BLDC or modified servo per axis, giving a short torque pulse in the cue direction.
2. Cue vs shared control: should the same actuators also carry continuous haptic shared control (Abbink et al.), or only discrete cues?
3. Integration with a real radio (EdgeTX/ELRS) and a real quad: latency budget from cue decision to felt pulse.
