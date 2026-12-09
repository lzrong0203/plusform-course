# check 用（學員不用看）：用另一份學員沒看過的帳（hidden.csv）跑
from sqlprobe import run

run("group.sql", "hidden.csv")
