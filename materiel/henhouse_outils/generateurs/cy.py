import pcbnew, sys
b=pcbnew.LoadBoard(sys.argv[1])
for r in sys.argv[2:]:
    f=b.FindFootprintByReference(r); bb=f.GetCourtyard(pcbnew.F_CrtYd).BBox()
    print(r,[round(pcbnew.ToMM(v)-40,1) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())])
