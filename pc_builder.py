# pc_builder.py : 게임과 예산을 바탕으로 PC 견적을 계산하는 함수 모음

PART_KEYS = ["cpu", "board", "gpu", "ram", "ssd", "psu"]
PART_NAMES = {
    "cpu": "CPU",
    "board": "메인보드",
    "gpu": "그래픽카드",
    "ram": "램",
    "ssd": "저장장치",
    "psu": "파워",
}


def read_table(filename):
    # CSV 파일을 읽어서 한 줄씩 딕셔너리로 만든 뒤 리스트에 담아요.
    table = []
    f = open(filename, "r", encoding="utf-8")
    lines = f.readlines()
    f.close()

    headers = lines[0].strip().split(",")

    for line in lines[1:]:
        line = line.strip()
        if line == "":
            continue

        parts = line.split(",")
        if len(parts) != len(headers):
            print("형식이 다른 줄은 건너뛰어요:", line)
            continue

        row = {}
        for i in range(len(headers)):
            key = headers[i]
            val = parts[i]
            # 숫자로만 되어 있으면 정수로 바꿔요.
            if val.isdigit():
                row[key] = int(val)
            else:
                row[key] = val
        table.append(row)

    return table


def find_game(game_name, game_table):
    for row in game_table:
        if row["game"] == game_name:
            return row
    return None


def find_group(group_num, group_table):
    for row in group_table:
        if row["group"] == group_num:
            return row
    return None


def cheapest_part(parts, kind, need):
    # kind 종류 중에서 성능(value)이 need 이상인 것 중 가장 싼 부품을 찾아요.
    cheapest = None
    for part in parts:
        if part["kind"] == kind and part["value"] >= need:
            if cheapest is None or part["price"] < cheapest["price"]:
                cheapest = part
    return cheapest


def cheapest_board(parts, socket):
    # CPU 소켓과 같은 메인보드 중 가장 싼 부품을 찾아요.
    cheapest = None
    for part in parts:
        if part["kind"] == "board" and part["socket"] == socket:
            if cheapest is None or part["price"] < cheapest["price"]:
                cheapest = part
    return cheapest


def make_all_builds(parts, group):
    # 조건을 만족하는 견적 조합들을 만들어 리스트로 돌려줘요.
    builds = []
    ram = cheapest_part(parts, "ram", group["ram"])
    ssd = cheapest_part(parts, "ssd", group["ssd"])

    if ram is None or ssd is None:
        return builds

    for gpu in parts:
        if gpu["kind"] != "gpu" or gpu["value"] < group["gpu"]:
            continue

        for cpu in parts:
            if cpu["kind"] != "cpu" or cpu["value"] < group["cpu"]:
                continue

            board = cheapest_board(parts, cpu["socket"])
            need_watt = (cpu["watt"] + gpu["watt"] + 100) * 1.3
            psu = cheapest_part(parts, "psu", need_watt)

            if board is not None and psu is not None:
                build = {
                    "cpu": cpu,
                    "board": board,
                    "gpu": gpu,
                    "ram": ram,
                    "ssd": ssd,
                    "psu": psu,
                }
                builds.append(build)

    return builds


def total_price(build):
    total = 0
    for key in PART_KEYS:
        total += build[key]["price"]
    return total


def score_of(build):
    # 그래픽카드 성능을 더 크게 반영해 점수를 계산해요.
    return build["gpu"]["value"] * 1000 + build["cpu"]["value"]


def pick_best(builds, budget):
    # 예산(budget) 이하인 견적 중 점수가 가장 높고, 같으면 가격이 싼 견적을 골라요.
    best = None
    for build in builds:
        price = total_price(build)
        if price <= budget:
            if best is None:
                best = build
            else:
                new_score = score_of(build)
                best_score = score_of(best)
                best_price = total_price(best)

                if new_score > best_score:
                    best = build
                elif new_score == best_score and price < best_price:
                    best = build
    return best


def cheapest_price(builds):
    if len(builds) == 0:
        return None

    lowest = total_price(builds[0])
    for build in builds[1:]:
        price = total_price(build)
        if price < lowest:
            lowest = price
    return lowest


def best_resolution(gpu, group):
    if gpu["value"] >= group["gpu"] * 4:
        return "2160p"
    elif gpu["value"] >= group["gpu"] * 1.78:
        return "1440p"
    else:
        return "1080p"


def is_valid(build, group, budget):
    if build["gpu"]["value"] < group["gpu"]:
        return False
    if build["cpu"]["value"] < group["cpu"]:
        return False
    if build["ram"]["value"] < group["ram"]:
        return False
    if build["ssd"]["value"] < group["ssd"]:
        return False
    if build["cpu"]["socket"] != build["board"]["socket"]:
        return False

    need_watt = (build["cpu"]["watt"] + build["gpu"]["watt"] + 100) * 1.3
    if build["psu"]["value"] < need_watt:
        return False

    if total_price(build) > budget:
        return False

    return True


def show_build(build, budget, group):
    print()
    print("[추천 견적]")
    for key in PART_KEYS:
        part = build[key]
        print(" ", PART_NAMES[key], ":", part["name"], "-", part["price"], "원")

    total = total_price(build)
    print("----------------------------------------")
    print("총 가격:", total, "원")
    print("남은 예산:", budget - total, "원")
    print("가능한 최고 해상도:", best_resolution(build["gpu"], group))