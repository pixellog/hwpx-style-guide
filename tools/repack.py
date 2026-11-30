import sys, zipfile
src, d, out = sys.argv[1:4]
with zipfile.ZipFile(src) as zi, zipfile.ZipFile(out, 'w') as zo:
    for info in zi.infolist():
        data = open(f'{d}/{info.filename}', 'rb').read()
        zinfo = zipfile.ZipInfo(info.filename, date_time=info.date_time)
        zinfo.compress_type = info.compress_type; zinfo.external_attr = info.external_attr
        zo.writestr(zinfo, data)
