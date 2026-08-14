import re
from pathlib import Path


def main():
    log_path = Path("stoneac.log")
    out_path = Path("outlog.log")

    if not log_path.exists():
        print(f"未找到 {log_path}，请确认文件在当前目录。")
        return

    # 匹配格式：时间戳 玩家名 (UUID) failed 检测名 ... VL:数字
    pattern = re.compile(r'\] (\S+) \([0-9a-fA-F-]+\) failed (\S+) .*? VL:\s*(\d+)')

    # player -> { check_name: max_vl }
    data = {}

    with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            m = pattern.search(line)
            if not m:
                continue

            player = m.group(1)
            check = m.group(2)
            vl = int(m.group(3))

            if player not in data:
                data[player] = {}

            # 同一玩家同一检测名只保留最高 VL
            if check not in data[player] or vl > data[player][check]:
                data[player][check] = vl

    # 玩家排序：按该玩家所有检测最高VL的总和从高到低
    sorted_players = sorted(
        data,
        key=lambda p: -sum(data[p].values())
    )

    with open(out_path, "w", encoding="utf-8") as out:
        for player in sorted_players:
            out.write(f"{player}:\n")

            # 检测名排序：按该玩家内最高VL从高到低
            sorted_checks = sorted(
                data[player].items(),
                key=lambda x: (-x[1], x[0])
            )

            for check, vl in sorted_checks:
                out.write(f"    {check} - {vl}\n")

    print(f"解析完成，结果已保存到 {out_path}")


if __name__ == "__main__":
    main()
