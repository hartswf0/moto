"""The reel's calf: the mutations' convex-shard model (mutations/src/calf.py, MESA:M2) re-drawn at 1280x720
as a heavier bovine emblem (lyre horns, dewlap, short legs). An object, not a likeness of anyone."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mutations', 'src'))
import calf

PARTS = {
    'body': ([(400, 330), (450, 300), (560, 290), (680, 294), (780, 276), (845, 258), (885, 290), (893, 352), (874, 422),
              (852, 470), (760, 484), (640, 480), (520, 486), (430, 476), (396, 440), (386, 380)], (640, 390)),
    'head': ([(832, 268), (862, 238), (900, 224), (938, 230), (968, 250), (1002, 298), (1016, 338), (1004, 360), (972, 360),
              (942, 350), (918, 384), (892, 424), (868, 432), (858, 380), (840, 320)], (880, 300)),
    'horn_far': ([(893, 234), (874, 204), (862, 168), (872, 132), (892, 118), (884, 150), (890, 190), (912, 226)], (900, 228)),
    'horn_near': ([(930, 232), (950, 196), (980, 166), (1012, 156), (1034, 166), (1004, 176), (978, 200), (956, 242)], (944, 236)),
    'fore_far': ([(786, 452), (826, 452), (822, 540), (820, 600), (788, 600), (790, 540)], (806, 455)),
    'fore_near': ([(834, 440), (878, 434), (868, 540), (866, 602), (832, 602), (836, 540)], (856, 440)),
    'hind_far': ([(420, 440), (472, 446), (462, 530), (458, 600), (428, 600), (432, 530)], (446, 445)),
    'hind_near': ([(472, 452), (524, 458), (512, 530), (512, 602), (480, 602), (484, 530)], (498, 455)),
    'tail': ([(396, 336), (380, 380), (372, 450), (366, 520), (350, 544), (374, 552), (386, 520), (392, 450), (404, 382)], (398, 340)),
}
ORDER = ['hind_far', 'fore_far', 'horn_far', 'tail', 'body', 'head', 'horn_near', 'hind_near', 'fore_near']
N_SEEDS = {'body': 56, 'head': 16, 'horn_far': 4, 'horn_near': 5, 'fore_far': 7, 'fore_near': 7, 'hind_far': 7,
           'hind_near': 7, 'tail': 5}

calf.W, calf.H = 1280, 720
calf.PARTS, calf.ORDER, calf.N_SEEDS = PARTS, ORDER, N_SEEDS
build_shards = calf.build_shards
specular = calf.specular
silhouette = calf.silhouette
