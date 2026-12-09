# check 用（學員不用看）：用作答檔旁邊那一份帳（entries.csv）跑
from sqlprobe import run

run("group.sql", "entries.csv")
