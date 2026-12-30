# Pick a cover from real footage

Use a local MP4 or MOV the user is authorized to process. Ask about destination, crop ratio and words that must remain visible. Never fetch a remote video or disclose people, private screens or account data. Skip unsafe frames and identify redactions needed before sharing.

1. Inspect the duration and shots locally. Choose distinct candidate times away from transitions. For an unfamiliar nine-second clip try seconds 1, 4 and 7. Use the user's exact time when supplied. If a frame is blurred try nearby times, preserving their labels. Never guess what a frame shows.
2. In an authorized environment use local Python 3.9+, Pillow and FFmpeg on PATH. Resolve files from this guide. Example with the bundled sample: `python3 frames.py demo.mp4 stills 1 4 7`. Supply a new directory and one to twelve nonnegative second values, each below the duration. Decimal seconds work. Each PNG uses the requested seek time. Actual decoded times may fall on the next frame. The sheet fits the whole image. If any seek fails, discard the partial set and retry in a fresh directory.
3. Open contact.png and compare the individual images at thumbnail size. Rank subject clarity, space for copy, crop survival and fidelity to the content. Reject fades, blinks and misleading expressions. The roller in the middle shot is a stronger process image than the final card when advertising an inking demonstration.
4. Return the contact sheet, best full-resolution PNG, requested time and one alternative with a reason. Check that the selected PNG opens. Point out any rotation or HDR color concern. Keep the source unchanged.

If tools are missing use supplied stills or give the user precise pause times for a local player. Do not claim a visual selection without seeing images. Never install tools or upload media.
