#!/usr/bin/env python3
# playbackCompare.py: are two mixing jobs the same draw? Compares the playback records (CrossingFramePlaybackInfoNew of
# the MixingModule, product mix of the step3_MIX files of chapter 10): the number of library collisions in every bunch
# crossing and the library event behind every slot. The TTbar journey (test/TTbar/10_SIM) uses it to check that its event
# carries exactly the pileup of the bbbar book.
#   python3 playbackCompare.py <step3_MIX file A> <step3_MIX file B>     exit status 0 if identical, 3 if not
import sys
from DataFormats.FWLite import Events, Handle


def draw(path):
    h = Handle('CrossingFramePlaybackInfoNew')
    for ev in Events(path):
        ev.getByLabel('mix', h)
        info = h.product()
        sizes = [int(s) for s in info.sizes_]
        ids = [int(info.eventInfo_[k].eventID().event()) for k in range(info.eventInfo_.size())]
        return info.minBunch_, sizes, ids
    sys.exit('playbackCompare: no event in %s' % path)


a, b = draw(sys.argv[1]), draw(sys.argv[2])
for name, (mb, sizes, ids) in (('A', a), ('B', b)):
    print('%s %s: bx %d.., collisions per bx %s, %d in all, library events %d..%d' % (
        name, sys.argv[1 if name == 'A' else 2].split('/')[-1], mb, ' '.join(map(str, sizes)), len(ids),
        min(ids) if ids else 0, max(ids) if ids else 0))
same = a == b
print('the same draw: %s' % ('yes' if same else 'NO'))
sys.exit(0 if same else 3)
