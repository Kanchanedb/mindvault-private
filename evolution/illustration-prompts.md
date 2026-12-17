# MindVault illustration prompts

The built-in image generator created the artwork for the [illustrated product history](../product-evolution.md). The rice recipe, cooking time and result are fictional. The Apply and Track evaluation uses counts from the [disposable test library](../next/api/eval/action_workflow.py). The category evaluation uses the [replay of past category choices](../product-evolution.md#product-evaluation). The illustrations contain no personal screenshots.

The seven chapters share navy ink `#172c4d`, cobalt arrows `#3159c9`, pale blue fills `#eaf0fa` and orange highlights `#ff883e`. Use the image files as the definitive artwork. Reusing a prompt can change the lettering or composition. Check each output against the chapter text and app controls.

## December 15, 2026 update

Paths below start at the repository root. The updated overview uses the earlier file from Git revision `d69c731` as references.

### product-evolution.png

Reference image `product-evolution.png`

```text
Update this MindVault introductory illustrated slide for the expanded guide. Wide landscape 16:9 on a pure white background. Keep the same navy hand lettering, circular orange asterisk in a cobalt orbit, blue rice bowl, pale blue washes, delicate cobalt outlines, orange twinkles and little smiling white robot. Replace the old five columns with SEVEN small scenes for seven chapters. Follow this text exactly and omit all other lettering. Large title "How MindVault evolved". Subtitle on a pale blue stripe "From a saved screenshot to a result you can remember".
Organize the middle into two orderly horizontal rows of four equal-width vignettes. Use the existing numbered blue discs before each header. TOP ROW left to right:
1 "Capture" — phone with the rice recipe picture, caption "Save the recipe".
2 "Index" — a document and a database on a laptop, caption "Find words and meaning".
3 "Connect" — rice bowl linked to two meal pictures, caption "Link it to meal prep".
4 "Ask" — a question bubble and a highlighted passage, caption "Simmer for 15 min [1]".
BOTTOM ROW left to right:
5 "Learn" — a blue folder with a green tick, caption "Confirm the category".
6 "Apply" — a kitchen timer and a cooking pot, caption "Try the recipe".
7 "Track" — a check on a notebook beside a bowl of rice, caption "Record the result".
Last lower right position is the same friendly robot gesturing to a speech bubble "The rice came out fluffy!" with no number or header. This replaces the old footer. Make every label clear, spelled correctly and easy to read. Avoid any extra captions, duplicate text, numerals or arrows between rows. Keep all elements fully within margins.
```

### evolution/06-apply.png

Reference image `evolution/05-learn.png`

```text
Illustrate the NEXT chapter of this exact MindVault educational sketchnote series. Wide 16:9 landscape white canvas filling the whole frame, 1672 by 941 or equivalent. Use the reference as the style and recurring characters. Replace every word, both example diagrams and their headings. Match the same bold rounded hand-lettered navy font, upper-left circular blue orbit and orange eight-spoke asterisk, powder blue brush stripe, crisp thin cobalt line drawing, orange sparkles and generous margins. No cropped words. Use the text given verbatim, only once, no extra words.
Main title at top "6. Apply a saved idea"
Subtitle on pale blue stripe "Turn an answer into a small experiment"
In the spacious center, two side-by-side equal frames joined by a blue right arrow. Left frame header "The saved answer". Show a picture of the same blue bowl of rice on a recipe screenshot with the line "Simmer for 15 min [1]" and a blue button labeled "Use this answer". Right frame header "Your experiment". An illustrated paper note with a small blue timer and a blue bowl of rice, title "Try the 15-minute simmer", a small calendar icon with "Review on Sunday", and one small blue button labeled "Create action". Keep the diagram simple. The two buttons should be legible and visually consistent.
Along the bottom show the same adorable white smiling robot with orange ears, gesturing to a pale blue speech bubble containing only "You can open the original recipe from the action." No other text or numbers.
```

### evolution/07-track.png

Reference image `evolution/05-learn.png`

```text
Illustrate a NEW chapter of this exact MindVault educational sketchnote series. Wide 16:9 landscape white canvas, 1672 by 941 or equivalent, filling the whole frame. Use the reference as the style and recurring characters. Replace every word, both example diagrams and their headings. Match the bold rounded hand-lettered navy font, upper-left circular blue orbit and orange eight-spoke asterisk, powder blue brush stripe, crisp thin cobalt line drawing, orange sparkles and generous margins. No cropped words. Use the text given verbatim, only once, no extra words.
Main title at top "7. Track what happened"
Subtitle on pale blue stripe "Come back on Sunday and record the result"
Two roomy side-by-side equal frames in the center, joined by a single blue right arrow. Left frame header "Review due". Show a phone with an orange rising sun, the words "Daily briefing", small picture of the same blue bowl of rice, the reminder "Try the 15-minute simmer" and one blue button "Record outcome". Right frame header "How did it work out?" Show a handwritten note with a green check beside the selected outcome "Worked" and the sentence "The rice came out fluffy." and a blue button labeled "Save outcome". Add a cobalt kitchen timer illustration and just a couple orange sparkles. Keep things simple.
Along the bottom show the same adorable smiling white robot with orange ears pointing at a blue-outlined bubble that says only "You decide if this result should change future suggestions." Do not include any other text or numbers.
```

## MindVault app theme for the December 15 snapshot

The capability map and both product evaluations retain the original evaluation date, wording and figures. The active light theme in `next/web/src/styles.css` uses a `#f4f7fb` canvas, white surfaces, `#172333` ink, `#e1e7f0` lines and `#3159c9` controls. The illustrations pair these surfaces and cobalt accents with the guide’s navy and the orbit icon’s orange. Treat the generated palette as a visual approximation.

Check all three images at 1536 × 1024. Seven capabilities are implemented and Challenge is on hold. The sample library has four reviewed actions, two distinct screenshots and zero quick Applied marks. The replay of 30 named category choices produced 25 strong matches, five misses and no incorrect strong matches. Accuracy on new uploads and testing on a physical iPhone remain open.

### mindvault-capabilities.png

Use `mindvault-capabilities.png` from revision `1af5a2c` as the first image and `next/web/public/icons/mindvault-180.png` as the second.

```text
Restyle the first reference into the MindVault app's visual language. Preserve the exact content and alignment of that specific graphic. Landscape 3:2, 1536 by 1024, a polished editorial product visual for a large screen. Use the second reference, the app icon, as the brand mark at top left: reproduce its circular dark navy disk with an eight-spoke orange asterisk, fine concentric blue orbital tracks and small cobalt and orange dots. No square tile. To its right, the bold wordmark "MindVault" in dark navy with the subtitle underneath. Small dark slate "December 15, 2026" at upper right. Keep a generous inset from the canvas edges.
Use the actual app theme throughout. Very light ice-blue #f4f7fb page background, white surfaces separated by soft hairline #dce4f1 blue-gray dividers and gently rounded corners. Rich dark navy #172c4d for high-contrast headings and slate #40516b for captions. Bold, clean, modern humanist sans type like Manrope and DM Sans with careful spacing. Strong cobalt #3159c9 for the section labels and checks, light periwinkle #eaf0fa accents. Vivid orange #ff883e sparingly for checkmarks or small details. Replace the original cream paper, mint, teal, green, yellows and grain completely. Neat dimensional flat vector illustrations in blue tones with crisp cobalt outlines and orange details, a very subtle connecting pale blue orbital curve with a few dots behind the illustrations. Keep each column centered and evenly spaced, consistent text baselines. Flat front view. All text must be legible with exact spelling, numbers, punctuation and case. No other words, decorations, navigation or branding.
Subtitle "From saved screenshots to action". Show eight capabilities in two rows, with precisely four columns per row. One cobalt check icon then "Implemented" above the whole first row. Top row left to right, illustration then bold heading then one caption per column:
1. Photos and a target with an orange arrow. "Recommend" / "Rank ideas for a goal"
2. Sunrise photo and an orange-rim clock. "Resurface" / "Bring back forgotten saves"
3. A photo and two feedback speech bubbles with a blue thumbs up and orange thumbs down. "Learn" / "Adapt to feedback"
4. A cobalt photo folder and a magnifying glass with a bar chart. "Library analytics" / "Show coverage and usage"
Bottom row. The second blue check and "Implemented" apply to only the first THREE columns. Left to right:
1. Two images linked by dots. "Connect" / "Find related ideas"
2. A checklist with an orange pencil. "Apply" / "Create an action"
3. An open journal with a progress line and clock. "Track" / "Review the result"
4. Put this final column on the far right in its own pale blue panel separated by a vertical divider. Label it with an empty circle and "On hold" in blue, next show an orange question mark between opposing pictures and arrows, then "Challenge" / "Spot conflicting claims". Keep that final status clearly distinct. Only render the quoted text. Omit numbering and slashes.
```

### product-evaluation-actions.png

Use `product-evaluation-actions.png` from revision `1af5a2c` as the first image and `next/web/public/icons/mindvault-180.png` as the second.

```text
Restyle the first reference into the MindVault app's visual language. Preserve the exact content and alignment of that specific graphic. Landscape 3:2, 1536 by 1024, a polished editorial product visual for a large screen. Use the second reference, the app icon, as the brand mark at top left: reproduce its circular dark navy disk with an eight-spoke orange asterisk, fine concentric blue orbital tracks and small cobalt and orange dots. No square tile. To its right, the bold wordmark "MindVault" in dark navy with the subtitle underneath. Small dark slate "December 15, 2026" at upper right. Keep a generous inset from the canvas edges.
Use the actual app theme throughout. Very light ice-blue #f4f7fb page background, white surfaces separated by soft hairline #dce4f1 blue-gray dividers and gently rounded corners. Rich dark navy #172c4d for high-contrast headings and slate #40516b for captions. Bold, clean, modern humanist sans type like Manrope and DM Sans with careful spacing. Strong cobalt #3159c9 for the section labels and checks, light periwinkle #eaf0fa accents. Vivid orange #ff883e sparingly for checkmarks or small details. Replace the original cream paper, mint, teal, green, yellows and grain completely. Neat dimensional flat vector illustrations in blue tones with crisp cobalt outlines and orange details, a very subtle connecting pale blue orbital curve with a few dots behind the illustrations. Keep each column centered and evenly spaced, consistent text baselines. Flat front view. All text must be legible with exact spelling, numbers, punctuation and case. No other words, decorations, navigation or branding.
Subtitle "Product evaluation". Cobalt check icon with bold section label "Apply and Track in a test library". Four equal columns with illustrations then bold headings then captions. From left to right:
1. Clipboard with a checked box and an orange pencil. "Task" / "Plan the next step"
2. A forked signpost with a check on one direction. "Decision" / "Make a choice"
3. A page with writing and a pen. "Draft" / "Prepare a message"
4. A fresh seedling with blue leaves and visible roots in a glass. "Experiment" / "Try a new idea"
Below a soft divider, a heading "Results with sample data" then three columns of very large, bold metrics above their precise labels. First cobalt "4" over "Actions reviewed", next cobalt "2" over "Distinct screenshots", last navy "0" over "Quick Applied marks". End with a full-width pale blue rounded band with a checked clipboard illustration on the left and the bold label "Next check" above the complete sentence "Try a review on iPhone and see if the timing helps." Only render the quoted text. Omit numbering and slashes.
```

### product-evaluation.png

Use `product-evaluation.png` from revision `1af5a2c` for the content, the restyled `product-evaluation-actions.png` above for the design and `next/web/public/icons/mindvault-180.png` for the logo. Supply them in that order.

```text
Restyle the first reference image, the four category features evaluation, as a companion page to the second reference image, the Apply and Track evaluation. Use the second image as the exact layout, visual design and typography template. Use the third reference as the MindVault icon. Produce one finished 3:2 landscape infographic, 1536 by 1024 pixels. Preserve every word, all punctuation, numbers and capitalization in the FIRST graphic. The content of the second image is only a style guide.

Match the second image's pale ice-blue #f4f7fb page, white rounded panels with hairline blue-gray borders, rich navy #172c4d ink, slate captions, bold cobalt #3159c9 labels and bright orange #ff883e accents, and modern humanist sans type like Manrope and DM Sans. Match the same visual proportions and margins as the second image throughout. Clean blue dimensional vector illustrations with crisp cobalt outlines, small orange details, pale blue oval shadows and a delicate pale blue orbital curve with occasional blue and orange dots connecting all four illustrations behind them. No teal, green, golden yellow, cream tint, paper, texture or grain.

Keep the header of the SECOND image identical. Top left, orbit mark with a navy center disk, orange eight-spoke asterisk and fine circular blue orbits, then the big navy wordmark "MindVault" and the slate subtitle "Product evaluation" beneath. Top right "December 15, 2026".

First large white panel with a round cobalt circle and white check followed by the bold cobalt heading "Four category features implemented". In one row, four evenly spaced columns, each with a large illustration, bold cobalt title and a centered slate two-line caption. Align title baselines. Fit all words comfortably. From left to right:
1. Blue folders, curved arrow to a white archive box with blue lid. "Manage categories" / "Rename, merge or archive while keeping feedback."
2. Three light blue keyword tags with checkmarks and an orange pencil. "AI keywords" / "Choose which local AI suggestions to save."
3. A blue folder with a white settings panel, two sliders and a circular blue check. "Adaptive rules" / "2 of 6 categories qualified. Both kept the standard rule."
4. Three small overlapping landscape photos in different shades of blue with a magnifying glass in front. "Discover topics" / "5 groups proposed across 80 screenshots."

Second white panel with bold dark navy heading "Replay of 30 past category choices". Three large metrics centered in three columns divided by two fine vertical lines as in reference two. Cobalt "25" above "Strong matches", cobalt "5" above "Missed matches", dark navy "0" above "Incorrect strong matches". Keep all three metric captions on one line each, in bold dark slate.

Full-width pale periwinkle rounded footer band. On the left, the same small blue outlined clipboard with an orange check as reference two. Next to it the cobalt heading "Next steps" above the complete sentence "Measure accuracy on new uploads and test all four features on an iPhone." Fit this entire sentence in the band, dark slate, on one line at a slightly smaller size if needed. Preserve the safe margins. Only render the quoted copy, no quotes, slashes, list numbers, or additional words.
```

## Earlier artwork

The cover and chapters 1–5 used the original five-stage overview and the MindVault app icon as visual references. The workshop illustrations informed the initial sketch. The original overview and its sketch prompts are included at the end for the design history.

### evolution/cover.png

```text
Create another polished 16:9 widescreen educational illustration for the supplied "How MindVault evolved" visual series. The first image is the approved art direction and recurring recipe example. Use the same hand-drawn style, white background, navy friendly thick marker handwriting, pale blue washes and fine cobalt outlines, same rice bowl and robot character. Second reference is the MindVault brand icon. Use the actual MindVault palette consistently. Dark ink navy #172c4d, saturated cobalt blue #3159c9 for lines, arrows, numbers and labels, ice-blue #eaf0fa fills, vivid tangerine #ff883e for small highlights, pointer strokes and the logo. White paper with ample breathing room. Use only a tiny touch of mint for a verification check. NO purple, violet, lavender, pink, neon, or gradients. Keep it warm, hand-lettered, charming, crisp and polished. The logo is an orange eight-spoked asterisk in a deep blue disc with thin blue orbital lines and dots as in reference 2. 16:9 landscape illustrated slide, edge to edge. This is a new image with a new composition. Keep every line legible, horizontal, with plenty of white space between subjects and a comfortable outer margin (4%). All text is specified between quotation marks, reproduce exactly, without printing the quotation marks. No extra headings, no code, no watermark, no page number. Make an editorial cover illustration with absolutely NO lettering or numbers anywhere. CRITICAL: The left 51 percent of the landscape must be entirely BLANK pure white for the presentation title which we add later. Place a single large delightful scene entirely on the RIGHT HALF. A detailed phone slightly tilted with the screenshot of a ceramic navy bowl of white rice and chopped scallions from the first reference. A little white recipe slip emerges from the phone with an orange highlighted line and a blue check mark, the robot from the reference is peering at it with a magnifying glass. A graceful thin orbital path in blue with a few amber and cobalt dots wraps around these objects. Soft blue contact shadow, white canvas, upbeat educational drawing. No text, no numbers, no headings, no logo, no borders, no panels. A single central object group on the right half. No element may spill onto the left half.
```

### evolution/01-capture.png

```text
Create another polished 16:9 widescreen educational illustration for the supplied "How MindVault evolved" visual series. The first image is the approved art direction and recurring recipe example. Use the same hand-drawn style, white background, navy friendly thick marker handwriting, pale blue washes and fine cobalt outlines, same rice bowl and robot character. Second reference is the MindVault brand icon. Use the actual MindVault palette consistently. Dark ink navy #172c4d, saturated cobalt blue #3159c9 for lines, arrows, numbers and labels, ice-blue #eaf0fa fills, vivid tangerine #ff883e for small highlights, pointer strokes and the logo. White paper with ample breathing room. Use only a tiny touch of mint for a verification check. NO purple, violet, lavender, pink, neon, or gradients. Keep it warm, hand-lettered, charming, crisp and polished. The logo is an orange eight-spoked asterisk in a deep blue disc with thin blue orbital lines and dots as in reference 2. 16:9 landscape illustrated slide, edge to edge. This is a new image with a new composition. Keep every line legible, horizontal, with plenty of white space between subjects and a comfortable outer margin (4%). All text is specified between quotation marks, reproduce exactly, without printing the quotation marks. No extra headings, no code, no watermark, no page number.
Top-left small orbit logo and a prominent single-line title in the top band. Match the title scale of the reference. In the lower band place one small friendly white robot from the reference, with orange ear details and a dark navy visor, pointing to the key takeaway in a fine blue-outline bubble. All drawings must fit entirely inside the page. Use one visually cohesive teaching scene with a clear reading order. The topic is an illustration that explains a real product change. Avoid repeating the 5-column layout from the reference.
Title “1. Capture a screenshot”. Subtitle “The first step was finding words inside a picture”.
Show three large scenes joined with two cobalt arrows. Left, a contact sheet of many tiny, sketched cooking and travel screenshots with a floating highlighted phone showing the familiar rice recipe with the bowl and the text “Simmer for 15 min”. Label “Save the original”. Center, the same screenshot with a blue beam of light scanning the line of text, plus a magnifying glass and a bold label “Read the text”. Small caption “Tesseract OCR on the Mac”. Right, a notebook page with pencil and two distinct sections. Label “Check and correct”. Show “Screenshot text” above the highlighted excerpt “Simmer for 15 min”, then a dashed divider and “My note” over the handwritten note “Try this on Sunday”. Put a tiny orange bookmark on the note. Keep those voices clearly separate.
Robot takeaway “The original stays on your Mac. You can correct the text anytime.”
```

### evolution/02-index.png

```text
Create another polished 16:9 widescreen educational illustration for the supplied "How MindVault evolved" visual series. The first image is the approved art direction and recurring recipe example. Use the same hand-drawn style, white background, navy friendly thick marker handwriting, pale blue washes and fine cobalt outlines, same rice bowl and robot character. Second reference is the MindVault brand icon. Use the actual MindVault palette consistently. Dark ink navy #172c4d, saturated cobalt blue #3159c9 for lines, arrows, numbers and labels, ice-blue #eaf0fa fills, vivid tangerine #ff883e for small highlights, pointer strokes and the logo. White paper with ample breathing room. Use only a tiny touch of mint for a verification check. NO purple, violet, lavender, pink, neon, or gradients. Keep it warm, hand-lettered, charming, crisp and polished. The logo is an orange eight-spoked asterisk in a deep blue disc with thin blue orbital lines and dots as in reference 2. 16:9 landscape illustrated slide, edge to edge. This is a new image with a new composition. Keep every line legible, horizontal, with plenty of white space between subjects and a comfortable outer margin (4%). All text is specified between quotation marks, reproduce exactly, without printing the quotation marks. No extra headings, no code, no watermark, no page number.
Top-left small orbit logo and a prominent single-line title in the top band. Match the title scale of the reference. In the lower band place one small friendly white robot from the reference, with orange ear details and a dark navy visor, pointing to the key takeaway in a fine blue-outline bubble. All drawings must fit entirely inside the page. Use one visually cohesive teaching scene with a clear reading order. The topic is an illustration that explains a real product change. Avoid repeating the 5-column layout from the reference.
Title “2. Search by words and meaning”. Subtitle “One screenshot can match two different ways”.
Make one horizontal fork-and-join diagram. Left: a phone with a recipe of a bowl of rice and the text “Simmer for 15 min”. Above the phone put “Rice recipe”. Middle: a cobalt fork to TWO separate illustrated horizontal lanes, one directly above the other. The upper lane shows word cards “rice” and “simmer” and a small magnifying glass. Title “Keyword search”. Caption “Match words in saved text”. The lower lane shows a blue mini array of dimension dots and a loose constellation of concept dots with a tiny bowl of rice. Title “Semantic search”. Caption “Compare local embeddings”. Both lanes merge at right into a short ranked stack of screenshot thumbnails in front of a database cylinder labeled “PostgreSQL”. Above it “Combine the rankings”. Put one small boxed label “Hybrid search” under the stack.
Robot takeaway “MindVault indexes each screenshot as a whole. Ask picks passages later.”
```

### evolution/03-connect.png

```text
Create another polished 16:9 widescreen educational illustration for the supplied "How MindVault evolved" visual series. The first image is the approved art direction and recurring recipe example. Use the same hand-drawn style, white background, navy friendly thick marker handwriting, pale blue washes and fine cobalt outlines, same rice bowl and robot character. Second reference is the MindVault brand icon. Use the actual MindVault palette consistently. Dark ink navy #172c4d, saturated cobalt blue #3159c9 for lines, arrows, numbers and labels, ice-blue #eaf0fa fills, vivid tangerine #ff883e for small highlights, pointer strokes and the logo. White paper with ample breathing room. Use only a tiny touch of mint for a verification check. NO purple, violet, lavender, pink, neon, or gradients. Keep it warm, hand-lettered, charming, crisp and polished. The logo is an orange eight-spoked asterisk in a deep blue disc with thin blue orbital lines and dots as in reference 2. 16:9 landscape illustrated slide, edge to edge. This is a new image with a new composition. Keep every line legible, horizontal, with plenty of white space between subjects and a comfortable outer margin (4%). All text is specified between quotation marks, reproduce exactly, without printing the quotation marks. No extra headings, no code, no watermark, no page number.
Top-left small orbit logo and a prominent single-line title in the top band. Match the title scale of the reference. In the lower band place one small friendly white robot from the reference, with orange ear details and a dark navy visor, pointing to the key takeaway in a fine blue-outline bubble. All drawings must fit entirely inside the page. Use one visually cohesive teaching scene with a clear reading order. The topic is an illustration that explains a real product change. Avoid repeating the 5-column layout from the reference.
Title “3. Connect related ideas”. Subtitle “A goal tells MindVault why you saved something”.
Use a single central illustrated relationship map with generous whitespace. At center draw the phone screenshot from the reference with its bowl of rice, labeled “Rice recipe”. From this screenshot branch out in three directions, each ending in a different drawing. Upper left: a cobalt-blue outlined folder “Recipes”, with a small nearby label “Category” attached by a plain solid line to the center. Lower left: an orange target labeled “Meal prep”, connected to the screenshot by a bold unbroken cobalt line, with the small caption “Goal you chose”. Right side: two beautifully drawn little snapshots “Lentil bowls” and “Vegetable rice”. Link these individually to the center with dashed blue curved lines. Right-side heading “Similar screenshot text”. Nothing else connects them. At the bottom of the graphic, a clear tiny line key with solid blue “Saved link” and dotted blue “Possible connection”.
Robot takeaway “A related screenshot can help you explore. A citation needs evidence.”
```

### evolution/04-ask.png

```text
Create another polished 16:9 widescreen educational illustration for the supplied "How MindVault evolved" visual series. The first image is the approved art direction and recurring recipe example. Use the same hand-drawn style, white background, navy friendly thick marker handwriting, pale blue washes and fine cobalt outlines, same rice bowl and robot character. Second reference is the MindVault brand icon. Use the actual MindVault palette consistently. Dark ink navy #172c4d, saturated cobalt blue #3159c9 for lines, arrows, numbers and labels, ice-blue #eaf0fa fills, vivid tangerine #ff883e for small highlights, pointer strokes and the logo. White paper with ample breathing room. Use only a tiny touch of mint for a verification check. NO purple, violet, lavender, pink, neon, or gradients. Keep it warm, hand-lettered, charming, crisp and polished. The logo is an orange eight-spoked asterisk in a deep blue disc with thin blue orbital lines and dots as in reference 2. 16:9 landscape illustrated slide, edge to edge. This is a new image with a new composition. Keep every line legible, horizontal, with plenty of white space between subjects and a comfortable outer margin (4%). All text is specified between quotation marks, reproduce exactly, without printing the quotation marks. No extra headings, no code, no watermark, no page number.
Top-left small orbit logo and a prominent single-line title in the top band. Match the title scale of the reference. In the lower band place one small friendly white robot from the reference, with orange ear details and a dark navy visor, pointing to the key takeaway in a fine blue-outline bubble. All drawings must fit entirely inside the page. Use one visually cohesive teaching scene with a clear reading order. The topic is an illustration that explains a real product change. Avoid repeating the 5-column layout from the reference.
Title “4. Check the answer”. Subtitle “Retrieval finds the passage that supports a reply”.
Use three connected teaching scenes left to right, two arrows. Left scene: the cook asking “How long should the rice simmer?” in a large pale-blue speech bubble, next to the familiar rice bowl illustration. Label “Your question”. Center scene: label “Find the evidence”. Two small labels “Keywords” and “Meaning” feeding a stack of recipe screenshots. A lens reveals one highlighted line of the rice recipe exactly “Simmer for 15 min”. Small caption “Up to 5 matching screenshots”. Right scene: label “Answer with a source”. A single large check and answer bubble “15 min [1]” with a thin curved arrow from [1] down to a small original rice screenshot with the same highlighted line. Small caption “Open the original”.
Robot takeaway “If the saved text can’t answer the question, MindVault can say so.” No other food times or extra questions.
```

### evolution/05-learn.png

```text
Create another polished 16:9 widescreen educational illustration for the supplied "How MindVault evolved" visual series. The first image is the approved art direction and recurring recipe example. Use the same hand-drawn style, white background, navy friendly thick marker handwriting, pale blue washes and fine cobalt outlines, same rice bowl and robot character. Second reference is the MindVault brand icon. Use the actual MindVault palette consistently. Dark ink navy #172c4d, saturated cobalt blue #3159c9 for lines, arrows, numbers and labels, ice-blue #eaf0fa fills, vivid tangerine #ff883e for small highlights, pointer strokes and the logo. White paper with ample breathing room. Use only a tiny touch of mint for a verification check. NO purple, violet, lavender, pink, neon, or gradients. Keep it warm, hand-lettered, charming, crisp and polished. The logo is an orange eight-spoked asterisk in a deep blue disc with thin blue orbital lines and dots as in reference 2. 16:9 landscape illustrated slide, edge to edge. This is a new image with a new composition. Keep every line legible, horizontal, with plenty of white space between subjects and a comfortable outer margin (4%). All text is specified between quotation marks, reproduce exactly, without printing the quotation marks. No extra headings, no code, no watermark, no page number.
Top-left small orbit logo and a prominent single-line title in the top band. Match the title scale of the reference. In the lower band place one small friendly white robot from the reference, with orange ear details and a dark navy visor, pointing to the key takeaway in a fine blue-outline bubble. All drawings must fit entirely inside the page. Use one visually cohesive teaching scene with a clear reading order. The topic is an illustration that explains a real product change. Avoid repeating the 5-column layout from the reference.
Title “5. Learn from feedback”. Subtitle “Your choices shape what comes back and where it belongs”.
Make a two-part illustrated teaching diagram, divided by a delicate blue line in the middle. Left: “Better reminders”. Draw the familiar rice screenshot on a morning briefing page, small sunrise. Two distinct action rows emanating from it, a thumbs-up “Useful” followed by a cobalt arrow to “Boost similar ideas”, and a check “Applied” followed by an arrow to “Retire this reminder”. Right: “Better filing”. Draw a blue folder with the label “Recipes” and the familiar rice recipe image, with a curved loop from the check on a tag “Confirm category” to a new illustrated pasta screenshot labeled “Future suggestion”. Caption “Only confirmed labels teach by example”. Visually distinguish these two feedback channels. Below both scenes, put the little orange-eared robot and his takeaway: “Applied records use. The next question is whether it helped.”
```

### Original overview before Apply and Track

```text
Edit the first reference poster to make the definitive branded opening slide of a MindVault visual story. Reference 2 is the actual app icon to use at upper left. Preserve exactly the first reference's charming visual story, five numbered scenes, bowls of rice, same arrows and illustrated phone, index, graph, question and feedback loop. Make only a color change to match the brand, and minor copy and spacing refinements as specified here. Use the actual MindVault palette consistently. Dark ink navy #172c4d, saturated cobalt blue #3159c9 for lines, arrows, numbers and labels, ice-blue #eaf0fa fills, vivid tangerine #ff883e for small highlights, pointer strokes and the logo. White paper with ample breathing room. Use only a tiny touch of mint for a verification check. NO purple, violet, lavender, pink, neon, or gradients. Keep it warm, hand-lettered, charming, crisp and polished. The logo is an orange eight-spoked asterisk in a deep blue disc with thin blue orbital lines and dots as in reference 2. 16:9 landscape illustrated slide, edge to edge.
Keep the handwritten title “How MindVault evolved” and subtitle “From a saved screenshot to an answer you can check”. Preserve all visible wording of the five panels and numbers, except change the Ask question to “How long should the rice simmer?” and make the answer “15 min [1]”. Keep “Simmer for 15 min” as the recipe text. Preserve robot and the full bottom takeaway and “Illustrative example” on the bottom right. Give the illustration a small comfortable margin all around, the robot must fit inside. No new text, no watermark, no new labels.
```

### Initial sketch for the overview

```text
This earlier prompt established the layout. The final overview prompt above replaced the workshop colors with the MindVault palette.

Create one polished widescreen teaching poster called “How MindVault evolved” based on the supplied whiteboard course sketches. The images are style references. Use all original MindVault content below, replacing the course-specific information. Landscape 16:9, generous margins on white paper. Use hand-lettered crisp black headings, generous readable ink lettering, fine violet outlines, pale lavender accents, a few mint green and sky blue elements, tiny twinkles, and small custom drawings just like the references. Plenty of whitespace. Header in large dark handwriting at upper left “How MindVault evolved”. Beside it draw a small navy circle containing an orange eight-spoke asterisk surrounded by a thin orbit. Subtitle “From a saved screenshot to an answer you can check”.
Main illustration: a single row of FIVE equally wide numbered teaching panels linked by short, clearly visible violet arrows in the gaps from left to right. Each panel has a thin purple hand-drawn outline, a small violet circled step number, big heading, a large specific illustration with labels and an explanation in dark text underneath. Across all five panels follow ONE illustrative recipe screenshot with a tiny bowl of rice. All lettering, numerals, labels and captions below in quotes should appear verbatim but no quote marks. Never draw the instructions. The text is concise to keep it large.
1 “Capture” — draw a phone with an image of a bowl of rice, a blue scanner beam and a separate extracted paper slip. Paper slip reads “Simmer for 15 min”. Caption “OCR makes screenshot text searchable.”
2 “Index” — the paper slip and a small array of dots flow into a local database cylinder labeled “PostgreSQL” on a tiny Mac. Small labels “Words” and “Embedding”. Caption “Each screenshot gets a place in the local index.”
3 “Connect” — hand-drawn miniature graph with three linked illustrated screenshots of meal ideas. Label the rice screenshot “Rice” and a separate tag on a solid line “Meal prep”. Caption “Goal links and related topics connect scattered saves.”
4 “Ask” — small question bubble “How long for rice?” followed by two arrows from “Keywords” and “Meaning” converging on a highlighted paper snippet and a mint checked answer “15 min [1]”. Caption “Ask finds a passage and cites the original.”
5 “Learn” — a green check on a folder marked “Recipes”, with a looping arrow from a thumb-up to a new food screenshot. Caption “Feedback guides suggestions and category matches.”
Below panels put a small friendly white robot with violet headphones, navy face and aqua eyes on the left, pointing to a single wide green outlined takeaway box saying “Today you can mark an idea as used. Next, what happened when you tried it?” In small violet type at lower right “Illustrative example”. No other text, no code blocks, no brand names from the supplied examples, no extraneous numbers, no duplicate panels, no artist signature. Preserve the light, airy, sketched look.
```
