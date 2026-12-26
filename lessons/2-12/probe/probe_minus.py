# check 用的小程式（學員不用看）：千分位拿掉、負號留著
from fix import to_int

print([to_int(t) for t in ("120", "2,480", "-90", "-1,300")])
