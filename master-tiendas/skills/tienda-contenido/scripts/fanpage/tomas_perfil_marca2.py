# arma tomas.json para las fotos de perfil (6 por fan page); el STYLE se pega a cada prompt
import io, json

STYLE = (" The main subject sits in the center of the square frame and fills the middle, because it will be cropped to a small circle."
         " Candid documentary photograph, shot on a consumer phone camera. Available natural light only, no studio lighting, no flash."
         " Slightly imperfect framing, mild handheld tilt, ordinary depth of field. Real lived-in Chilean setting."
         " Muted realistic colour, no colour grading, no filter. Absolutely no text, no captions, no watermarks, no logos,"
         " no brand labels, no graphic overlays. Must not look like an advertisement or stock photography.")

NOSOTRAS = {
 'nos1': "Close-up of two hands of a woman in her fifties, a simple wedding ring, wrapped around a ceramic mug of steaming herbal tea, sleeves of a knitted cardigan pulled over the wrists. Soft morning window light, a blurred kitchen behind.",
 'nos2': "Close-up of several women's hands of different ages joined together on top of each other in the middle of a kitchen table with a floral oilcloth, like a small support group, mugs blurred at the edges. Warm afternoon light. No faces.",
 'nos3': "Close-up of one woman's hand pouring hot water from a steel thermos into another woman's floral ceramic mug that holds a tea bag, steam rising, over a table with an oilcloth. Only hands and mugs visible.",
 'nos4': "Top-down close-up of a mug of warm water with a slice of ginger and a lemon wedge on a worn wooden kitchen table, a teaspoon and a few crumbs beside it, a woman's fingers touching the handle at the edge of frame. Morning light.",
 'nos5': "A woman seen from behind from the shoulders up, grey-streaked hair in a loose clip, standing at a kitchen window with a lace curtain, holding a mug, looking out at a Chilean neighbourhood. Soft backlight. Face not visible.",
 'nos6': "Close-up of a woman's hand holding a small bunch of fresh herbs and a piece of ginger root just picked, over a garden bed in a Chilean backyard, a garden glove on the other hand blurred. Late afternoon light.",
}
HOMBRE = {
 'hom1': "Close-up of a pair of worn hiking boots with dried mud standing on a dusty dirt trail in the Andes foothills of central Chile, dry scrub and the mountain range softly blurred behind. Early morning light.",
 'hom2': "Close-up of a man's weathered hand holding a white enamel mug with steam rising, the snowy Andes softly blurred in the background at sunrise. A fleece sleeve visible.",
 'hom3': "A narrow dirt trail climbing a dry hill toward the snowy Andes mountain range in central Chile, rocks and scrub on both sides, nobody on it. Low golden morning light.",
 'hom4': "A man in his forties seen from behind, cap and small backpack, standing on a rocky hilltop at sunrise with the snowy Andes in front of him, framed from the waist up so he fills the center. Face not visible.",
 'hom5': "A steel thermos and an enamel mug resting on a flat granite rock on a hilltop, the valley of Santiago with morning haze and the Andes behind, a pair of trekking poles leaning on the rock.",
 'hom6': "Close-up of a man's hand gripping a trekking pole on a steep rocky trail, forearm with a fleece sleeve pushed up, dust on the boots below, the valley far below out of focus. Morning light.",
}
tomas = [{'n': k, 'ar': '1:1', 'prompt': v + STYLE} for k, v in {**NOSOTRAS, **HOMBRE}.items()]
io.open('tomas.json', 'w', encoding='utf-8').write(json.dumps(tomas, ensure_ascii=False, indent=1))
print(len(tomas), 'tomas')
