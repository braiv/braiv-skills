---
name: talking-head-split-short
description: Turn a raw talking-head video (portrait or landscape) plus its transcript into a stitched 1080x1920 (9:16) short. The speaker is cropped into the bottom of the frame, a HyperFrames animation that follows the story fills the top, and word-by-word captions sit in the seam between them. Use when someone supplies a talking-head clip and a transcript and wants a split-screen short, a reel or a TikTok with animation above the speaker. Runs every edit through ffmpeg-skill's own scripts; depends on ffmpeg-skill, hyperframes and hyperframes-cli.
license: MIT
---

# Talking-Head Split-Screen Short

Build a 9:16 short with an animation on top and the speaker underneath, with word-by-word captions in between.

## Depends on
- **ffmpeg-skill** for every media step: probing, cropping, scaling, stacking, caption burn-in, audio, loudness, checks and contact sheets. Follow its own rules, including its rule to never run raw ffmpeg or ffprobe.
- **hyperframes** (read first) and **hyperframes-cli** for building, previewing and rendering the top animation and, if wanted, a caption overlay. The **media-use** skill (part of the HyperFrames skills) covers the HyperFrames transcription command.
- Needs FFmpeg 6.1 or newer and Python 3.10 or newer (for ffmpeg-skill), and Node 22 or newer (for HyperFrames). No transcription engine is required; see Step 3 for what happens without one.

## Inputs
1. Raw talking-head video, portrait or landscape (mp4 or mov).
2. Transcript: plain text, or SRT/VTT with timings, or a JSON with word timings.
3. Optional: a short brief for the top animation (style, colors, what to emphasize).
4. Optional settings. Defaults in brackets:
   - bottom_pct: share of the frame for the speaker [0.55]. The top gets the rest.
   - face_x, face_y: face center as fractions of the source frame [found from a contact sheet, otherwise ask].
   - fps [30], target loudness [-14 LUFS].

Confirm the plan (layout split, animation idea, caption style) with the person before rendering. Work in a job folder (for example work/) so temporary files are easy to remove at the end.

## Layout math (1080x1920)
- Bottom height B = round(1920 * bottom_pct / 2) * 2. Default: 1056.
- Top height T = 1920 - B. Default: 864.
- Seam band: about 140px centered on the line where the top and bottom meet. Captions live here.
- Platform safe zones: keep text out of the bottom 15% (y > 1632) and out of the right-hand icon rail (x > 940 for y between 900 and 1650). look.py --safe tiktok shades these areas on a sheet so you can check them.

## Step 1: Probe and crop the speaker (ffmpeg-skill)
1. Probe with ffmpeg-skill: python3 <skill-dir>/scripts/probe.py input.mp4 --json
   Read the displayed width and height, duration, fps, rotation and whether the source looks variable frame rate. Plan from these numbers.
2. Find the face or person position with a contact sheet: python3 <skill-dir>/scripts/look.py input.mp4 --tiles 3x3
   Look at the sheet. If you can't tell where the face is, ask for the face center. Do not guess.
3. Work out a crop rectangle in source pixels (after display rotation) whose aspect ratio is 1080 : B. Center it on the face horizontally. Vertically, place the eyes about 35 to 40 percent from the top of the rectangle so the head and shoulders stay in frame with headroom. Keep the rectangle inside the frame.
4. Cut that rectangle: python3 <skill-dir>/scripts/crop.py input.mp4 --rect W:H:X:Y -o work/speaker_crop.mp4
   (crop.py is an alias of fit.py --rect. The rectangle must be even and inside the frame.)
5. Scale it to the bottom window and make it constant 30fps: python3 <skill-dir>/scripts/fit.py work/speaker_crop.mp4 --width 1080 --height B --fps 30 -o work/speaker.mp4
   Because the rectangle already has the aspect ratio of 1080 : B, this only scales; it does not crop further.
6. Landscape input: the same steps apply. Pick the 1080 : B rectangle around the speaker, which removes the sides of a wide frame. If the source is much taller than needed, trim the lower body, never the head and shoulders.
7. Check one frame: python3 <skill-dir>/scripts/look.py work/speaker.mp4 --at 1
   The head must not touch the top edge and the shoulders should be visible. fit.py also reports crop_check warnings; look at any review points it names.

## Step 2: Build the top animation with HyperFrames
1. Read the hyperframes skill first, then scaffold a project with hyperframes-cli at 1080 x T (default 1080 x 864), 30fps, with a duration equal to the video's duration.
2. Split the transcript into narrative beats (a beat is one idea, usually 2 to 6 seconds). Write the beat list with start and end times before building anything.
3. Animate one clear visual per beat: a diagram, a key phrase, an icon, a simple chart. Keep text large (at least 56px), keep 40px padding inside the top area, and keep the first beat visible within 0.5 seconds so the short opens strong.
4. Use plain, glossy, coded visuals. Do not use screenshots of other people's content, and do not show private data.
5. Render with hyperframes-cli to work/top.mp4. Check with its frame inspection that nothing is clipped. Confirm the size and length with probe.py.

## Step 3: Word-level timing and captions
Get word timings in this order. Stop at the first one that works, and write down which one you used.

1. **Supplied word timings.** If the transcript is a JSON with word start and end times (a whisper-style words file), use it as it is.
2. **HyperFrames transcription.** Run the HyperFrames transcribe command from the media-use skill (npx hyperframes transcribe, or node transcribe.mjs --input) on the video's audio. It writes a transcript with words and start and end times, using a local Parakeet engine or whisper.cpp. It only works if one of those engines is installed (whisper.cpp can be built on first use). If none is installed or it fails, go to the next step.
3. **ffmpeg-skill transcription.** python3 <skill-dir>/scripts/caption.py input.mp4 --transcribe --write-srt work/auto.srt
   This needs a local engine too (parakeet-mlx, parakeet-cli, whisper-cli, faster-whisper or whisper). caption.py --karaoke uses real word timings when a whisper-style <stem>.json or <stem>.words.json sits next to the SRT. If no engine is installed, go to the next step.
4. **Braiv, only if the clip is already a video in Braiv.** Braiv's transcript and subtitle tools (the subtitles come as SRT or VTT) read the transcript of a video already stored in Braiv, by its video id. Do not upload a new video to Braiv just for this unless the person asks. Treat what comes back as line-level timings unless you can see word times in it.
5. **Estimate (always works, no engine needed).**
   - SRT/VTT given: for each cue, split the cue's duration across its words in proportion to each word's syllable count (count vowel groups; a word gets at least one).
   - Plain text only: spread all the words across the spoken part of the audio the same way, weighted by syllables. Use silence.py if you want to find where speech starts and ends.
   - Mark these timings as ESTIMATED in the notes and in the QA list, and check them by eye.

When step 2, 3 or 4 gives a transcript, compare its words with the supplied transcript. Keep the supplied words (never rewrite them) and use the measured times. If they disagree a lot, flag it.

Captions:
1. Group words into caption chunks of 2 to 4 words (one line, about 22 characters per line at a readable size).
2. Word-by-word highlight, either way:
   - ffmpeg-skill: python3 <skill-dir>/scripts/caption.py work/stacked.mp4 --srt work/captions.srt --karaoke --karaoke-style word
     With a words file next to the SRT it uses the real word timings. Without one, --karaoke-timing even splits the cue equally, and energy follows the speech loudness.
   - Or a HyperFrames caption overlay rendered with transparency, placed with overlay.py.
3. Position: captions go in the seam band centered on y = T. caption.py's --position offers named spots such as top, center and bottom, so for an exact seam position write an ASS file with a \pos(540,T) tag and pass it with caption.py --ass work/captions.ass. Captions must not cover the face. If the seam would cover the speaker's head, move the captions up into the bottom of the top area. Keep them out of the bottom 15% and the right icon rail. Use --platform tiktok if you want the destination's side safe margins applied.

## Step 4: Stack, add the original audio, loudness and export (ffmpeg-skill)
There is no vstack script in ffmpeg-skill, but overlay.py places a video layer at an exact X,Y on another video, and background.py makes a blank canvas. Use those. grid.py is not right here because it letterboxes every clip into equal cells and labels them.

1. Blank 1080x1920 canvas of the video's length: python3 <skill-dir>/scripts/background.py -o work/canvas.mp4 --duration D --width 1080 --height 1920 --color 0x000000
2. Put the top animation at the top: python3 <skill-dir>/scripts/overlay.py work/canvas.mp4 --video work/top.mp4 --position 0,0 --margin 0 -o work/stack_top.mp4
3. Put the speaker below it: python3 <skill-dir>/scripts/overlay.py work/stack_top.mp4 --video work/speaker.mp4 --position 0,T --margin 0 -o work/stacked.mp4
   Check the placement in each result (the placement box should be 1080 x T at 0,0 and 1080 x B at 0,T).
4. Bring back the original audio (the canvas is silent): python3 <skill-dir>/scripts/audio.py work/stacked.mp4 --replace input.mp4 -o work/with_audio.mp4
   Always take the audio from the original input, never from the animation.
5. Burn the captions: python3 <skill-dir>/scripts/caption.py work/with_audio.mp4 --ass work/captions.ass -o work/captioned.mp4
   (Skip this if the captions were part of the HyperFrames render or were placed as an overlay in step 3.)
6. Loudness to -14 LUFS: python3 <skill-dir>/scripts/loudness.py work/captioned.mp4 -I -14 --tp -1 -o work/normalized.mp4
7. Export for the platform: python3 <skill-dir>/scripts/export.py work/normalized.mp4 --preset reels -o out.mp4
   (Use --preset tiktok or --preset shorts if that is the destination. Check the output is H.264, AAC, 1080x1920, 30fps with probe.py.)

Raw ffmpeg: not needed for any step above. Every media step is covered by an ffmpeg-skill script. If a future case truly is not covered by any of its scripts, ffmpeg-skill says to say so and name the closest option rather than run raw ffmpeg. Ask the person before doing otherwise.

## QA checklist (run before delivering)
- Duration: probe.py out.mp4 --json. It must match the source within 0.1 seconds. Audio and video lengths must match.
- Format: python3 <skill-dir>/scripts/check.py out.mp4 --platform reels (or tiktok/shorts). Fix failed format rows and mention warnings.
- Loudness: about -14 LUFS integrated, true peak at or below -1 dBTP (loudness.py --measure-only).
- Captions in sync: spot check at least 5 timestamps spread through the video, including the first and last words. If the timings were estimated, say so and check more points.
- Face: no cropped forehead or chin in any sampled frame. Eyes about 35 to 40 percent down the bottom window.
- Safe zones: look.py out.mp4 --safe tiktok --tiles 3x3. No text in the bottom 15% or in the right icon rail, and no text clipped at the edges.
- Contact sheet: python3 <skill-dir>/scripts/look.py out.mp4 --tiles 3x3 -o contact
  Keep the sheet it writes (contact_sheet.png) with the final output.
- Report anything you could not check.

## Cleanup (after QA passes)
Delete temporary files made along the way: contact sheets and frame samples used to find the face, cropped and scaled intermediates, the blank canvas, stacked and captioned intermediates, generated SRT/ASS copies you don't need, and HyperFrames render scratch files. Keep: the original input, the final out.mp4, the final contact sheet, the beat list and the word-timing file that was used. Never delete or overwrite the source video. Only delete files inside this job's own work folder.

## Deliver
Send out.mp4, the contact sheet, the beat list, and a short note listing the settings used (split, face position, caption style), which word-timing source was used (and whether it was estimated), and anything that needs a human decision. Do not post or publish anywhere without the owner's approval.

## Common problems
- Speaker looks stretched: the crop rectangle did not have the aspect ratio of 1080 : B. Redo the rectangle, then scale.
- Captions drift: the timings were estimated from line-level cues, or the transcript and the audio disagree. Try a transcription step higher in the order, or nudge the ASS timings.
- Soft text: render the animation at the final size, not smaller and upscaled.
- Out of sync audio: variable frame rate source. fit.py --fps 30 conforms it.
