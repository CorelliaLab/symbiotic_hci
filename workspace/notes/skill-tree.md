# The Level 1 skill tree

The tree is drawn inverted, like the sketch in the original notes: the root sits at the bottom and everything grows up from it. A node's parents are the skills it is built on.

The tree has five tiers above the root. In the sim, hover any node to see its tooltip.


| Node | Built on | Rated by |
|---|---|---|
| Stick basics | (root) | Mean of the three fundamentals |
| Throttle | basics | Altitude error vs the reference, every frame |
| Heading | basics | Nose-to-velocity angle, every frame above 3 m/s |
| Pitch & roll | basics | Sideways distance from the line, every frame |
| Speed | throttle, pitch & roll | Speed vs the reference speed, every frame |
| Coord. turn | heading, pitch & roll | Posts: Sweeper (G2), Return sweeper (G11). Beat: roll |
| Gate line-up | heading, pitch & roll | Distance from centre at every gate |
| Climb | throttle, speed | Post: High gate (G3). Beat: throttle up |
| Dive | throttle, speed | Post: Low gate (G4). Beat: throttle down |
| Braking turn | speed, coord. turn | Post: G5. Beats: pitch back, then roll |
| Slalom | coord. turn, gate line-up | Post: G6–G8. Beats: roll left, right, left |
| Split-S (analog) | dive, coord. turn | Post: G9→G10. Beats: throttle down, roll |
| Racing line | climb, braking turn, slalom, split-S | (ideal lap time / your lap time)^1.5 × gates made |

## Skill posts (the CAP/PAP part)

A **post** belongs to one skill and one gate. It holds one or more **beats**. A beat is *one stick, one direction, one moment*. The designer only writes the key axis and a search window, such as "roll, between gate 4 and gate 5". `buildBeats()` then:

1. scans the reference trajectory's demand on that axis inside the window. The demands are vertical acceleration for throttle, along-track acceleration for pitch, sideways acceleration for roll, and turn rate for yaw;
2. takes the peak, and drops the beat if the peak is too small to matter;
3. walks back from the peak to where the demand first exceeds 30 % of it. That point is the **onset**, and it's where the green post stands.

At runtime, each beat opens `lead` seconds before the drone reaches its onset: *time to onset* = distance along the track ÷ current speed. If the cue policy allows, the beat fires a cue when it opens. The pilot then has `lead + 1 s` to move that axis the right way, either by a clear step from where the stick was or by at least half of what the expert wants right now. A hit scores `0.5 + 0.5·exp(−|lateness| / 0.6 s)`, and a miss scores 0.

When the drone reaches the post's gate:

- post score = 0.6 × mean beat score + 0.4 × gate quality;
- gate quality = 1 − (offset / half-width)², with a floor of 0.2. A clip scores 0.15 and a miss scores 0;
- the skill's rating moves 35 % of the way toward the post score. On the calibration lap, the first score is taken as the rating directly.

## Help and cue fading

- `assist(skill) = 0.8 · (1 − rating) · exp(−clean_reps / 6)`.
  - A clean rep is a post score over 0.7. A poor rep takes one back.
  - The active skill's help applies to every axis. Throttle and heading always get at least their own fundamental's help.
- A beat is cued while the skill's rating is under 75 %, **or** the pilot has fewer than 3 clean hits in a row on it, **or** the predicted miss distance is over 2.5 m.
- During the rating lap there are no cues and no help, apart from the ground-safety floor.

All the constants are in `CFG` in the sim, in one place, so they are easy to sweep.
