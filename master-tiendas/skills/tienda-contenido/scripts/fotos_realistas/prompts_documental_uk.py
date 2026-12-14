# -*- coding: utf-8 -*-
"""Los 25 prompts de imagen para los advertoriales UK. gpt_image_2 via Higgsfield."""

# Estilo comun — sacado de GUIA_FOTOS_NATIVOS.md (los 5 arquetipos que ganan)
STYLE = ("Candid documentary photograph, shot on a consumer phone camera. Available natural light only, "
         "no studio lighting, no flash. Slightly imperfect framing, mild handheld tilt, ordinary depth of field. "
         "Real lived-in British home, authentic UK details (UK three-pin sockets, electric kettle, sash or uPVC "
         "window, British newspapers, mugs of tea). White British people. Muted realistic colour, no colour grading, "
         "no filter. Absolutely no text, no captions, no watermarks, no logos, no graphic overlays. "
         "Must not look like an advertisement or stock photography.")

POUCH = r'D:\CarpetaAnterior\MARCA1_AJO\pouch_garlic_marca3.png'

# id, aspect_ratio, prompt, [ref images]
PROMPTS = [
    # ---------- D · EL ESCEPTICO DEL CAJON ----------
    ("D01", "1:1",
     "Top-down view into an open kitchen drawer in a British home. Inside, a jumble of half-used supplement "
     "tubs and bottles: a beetroot capsules tub, a magnesium bottle, a CoQ10 bottle three-quarters full, and "
     "four white plastic garlic capsule bottles. Some lids off. Dust in the corners of the drawer. A hand at "
     "the edge of frame holding the drawer open. Morning window light falling across it."),

    ("D02", "1:1",
     "Head and shoulders portrait of a British man aged 62, silver hair, open-collar shirt no tie, kind "
     "unpolished face, faint smile. Sitting at home, bookshelf and doorway softly out of focus behind him. "
     "Looks like a photo taken by a family member, not a professional headshot."),

    ("D03", "1:1",
     "Hand-drawn two-colour notebook diagram on plain cream paper, photographed flat on a wooden table. "
     "It shows a garlic capsule entering a simple outline of a stomach, the molecule breaking apart into "
     "scattered fragments inside, and an arrow toward a blood vessel that stops short and does not arrive. "
     "Drawn in dark ink and one muted red, the way a pharmacist would sketch it to explain something. "
     "No printed text, no labels, no words."),

    ("D04", "3:2",
     "Two whole garlic bulbs side by side on a slate board, photographed from above in window light. "
     "On the left a fresh pale creamy-white bulb. On the right the same bulb after long ageing: deep dark "
     "brown, almost black, wrinkled and dense. Stark honest contrast between the two. No text, no labels."),

    ("D05", "3:4",
     "Close-up phone photo of the back label of a cheap supermarket garlic supplement bottle, held in an "
     "older person's hand. The small-print ingredients block is in focus. Kitchen worktop blurred behind. "
     "Slightly angled, one edge of the label catching the light. Illegible fine print, no readable words."),

    ("D06", "1:1",
     "The product pouch standing upright on a British kitchen worktop beside a home blood pressure monitor "
     "with its cuff coiled, and a mug of tea. Morning light through a kitchen window. Everyday domestic scene, "
     "not a studio product shot. Keep the pouch label exactly as in the reference image, reproduce it faithfully. "
     "No wall sockets or electrical outlets visible anywhere in the frame; if any socket appears it must be a "
     "British three-pin square-pin socket, never an American outlet.",
     [POUCH]),

    ("D07", "3:4",
     "An open lined notebook on a kitchen table with a single blood pressure reading written by hand in biro, "
     "with a date beside it. A pen resting on the page. A blood pressure monitor cuff partly in frame. "
     "Handwriting is loose and genuine. Shot from above at a slight angle, phone camera, kitchen light."),

    ("D08", "3:2",
     "A British man in his late sixties standing up from a fabric armchair in a modest living room, mid-motion, "
     "not holding the armrest or the doorframe. Late afternoon light through net curtains. Television off. "
     "Patterned carpet, radiator on the wall. Ordinary evening at home."),

    ("D09", "3:4",
     "First-person point of view looking down: an older person's hand holding a home blood pressure monitor "
     "with a reading on its screen, and beside it on the table an open notebook showing an earlier reading "
     "written by hand. Both visible in the same frame. Kitchen table, daylight, slight tilt."),

    ("D10", "3:2",
     "A lined notebook lying open on a GP consulting room desk, several blood pressure readings listed by "
     "date in biro down the page. Edge of a computer keyboard and a blood pressure cuff in frame. "
     "Clinical but ordinary NHS surgery room, daylight through a blind."),

    # ---------- A · EL DEL CARRUSEL ----------
    ("A01", "1:1",
     "A renovated 1970s British kitchen at dawn, flat grey morning light coming through the window above the "
     "sink. A man in his late fifties stands at the worktop with his back half turned, kettle just boiled, "
     "steam rising. Three pill packets lined up beside his mug. Quiet, unglamorous, slightly melancholy."),

    ("A02", "3:2",
     "Tight close-up looking down at a small area of an English kitchen worktop. Nobody in the picture, no "
     "person, no hands, no arms. Filling the frame: a half-used blister strip of tablets with several empty "
     "popped bubbles, a glass of water, and a folded printed prescription slip. Morning light from the side. "
     "Crumbs and a tea ring on the surface. Nothing staged, nothing tidied. The objects on the worktop are the "
     "only subject of the photograph. Framed low and tight so no wall and no electrical socket appear anywhere "
     "in the picture; absolutely no American power outlets."),

    ("A03", "3:2",
     "A British man in his mid-fifties standing in the small back garden of a terraced house, wearing a coat, "
     "writing a number into a small notebook. Blood pressure monitor cuff still around his upper arm under the "
     "rolled sleeve. Grey overcast sky, wheelie bin and fence panels behind him."),

    # ---------- B · EL BORDERLINE ----------
    ("B01", "1:1",
     "Small British kitchen, grey morning light through the window. A fit man of about 44 in running kit, "
     "still slightly sweaty, sitting at the table with a blood pressure cuff on his arm and a sports watch on "
     "the worktop beside him. He is staring at the monitor with a flat, frustrated expression. "
     "Trainers by the back door."),

    ("B02", "1:1",
     "Extreme close-up of an old thermostatic radiator valve, painted over many times, at the skirting board "
     "of an old British house. Chipped gloss paint, slight rust at the collar, seized in place. "
     "Available light, shallow focus, dust on the skirting."),

    ("B03", "3:4",
     "A man's hand holding a British supermarket supplement bottle turned around to read the back label. "
     "Fingers gripping the sides. Supermarket shelf softly blurred behind, price labels unreadable. "
     "Phone photo taken in the aisle, slight motion blur. No readable text."),

    ("B04", "3:2",
     "Two middle-aged men in running gear standing in a British park car park at sunrise, breath visible in "
     "cold air, one looking at a sports watch on his wrist while the other listens. Hi-vis running jackets, "
     "wet tarmac, bare trees. Ordinary club run morning."),

    # ---------- C · EL ANSIOSO DEL TENSIOMETRO ----------
    ("C01", "1:1",
     "A British man in his mid-fifties sitting on the edge of the bed in a dark bedroom in the middle of the "
     "night, blood pressure cuff on his upper arm, the monitor's small screen the only light on his face. "
     "Duvet pushed back, curtains closed, bedside lamp off. Tense, sleepless, alone."),

    ("C02", "3:2",
     "A British kitchen table in the morning, natural window light. A home blood pressure monitor sits on the "
     "table beside an open notebook with several readings written by hand, a mug of tea and a pen. "
     "Nobody in frame. Calm, orderly, the opposite of panic."),

    # ---------- E · EL DEL COLESTEROL ----------
    ("E01", "1:1",
     "Close-up of an open wooden sideboard drawer in a British home, natural window light. Inside: an unopened "
     "box of tablets turned face down so nothing on it can be read, a couple of plain unlabelled supplement tubs, "
     "an old pair of reading glasses, plain unbranded spare batteries and a folded plain paper bag. A woman's "
     "hand resting on the open drawer front. Every label and box in the drawer is blank or turned away: no "
     "readable words, no numbers, no brand names anywhere in the picture."),

    ("E02", "3:4",
     "The hands of a woman in her early sixties turning a supplement bottle around on a British kitchen worktop "
     "to read the back label, reading glasses pushed up on her head. Soft daylight from the window. "
     "Rings on her fingers, kettle and tea caddy behind. No readable text on the label."),

    ("E03", "3:2",
     "A woman in her early sixties sitting across from her female GP in an ordinary NHS surgery consulting "
     "room, a printed blood results sheet on the desk between them. Both mid-conversation, the patient talking, "
     "the doctor listening. Blue office chairs, blind half-drawn, computer monitor turned away."),

    # ---------- F · EL TERCERO-COMPRADOR ----------
    ("F01", "1:1",
     "A woman in her early sixties sitting alone at a British kitchen table in morning light, looking at her "
     "phone with a worried, thoughtful expression. A man's reading glasses and a pill organiser sit on the "
     "table across from her, his chair empty. Two mugs, one untouched."),

    ("F02", "3:2",
     "Close-up of an older man's swollen ankles, trousers rolled up, feet in slippers on a patterned British "
     "living room carpet in front of a sofa. Sock elastic marks pressed into the skin. Afternoon light through "
     "net curtains. Unflattering, honest, domestic."),

    ("F03", "3:2",
     "An older British couple sitting together on a living room sofa. She is steadying his arm while he takes "
     "his blood pressure with a home monitor resting on his knee. He looks faintly impatient, she is focused "
     "on the screen. Warm lamp light, framed family photos on the wall behind them."),
]
