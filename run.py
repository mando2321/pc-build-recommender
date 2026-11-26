# run.py : 게임 이름과 예산을 입력받아 추천 견적을 보여 주는 실행 파일
import pc_builder as pb

game_table = pb.read_table("games.csv")
group_table = pb.read_table("groups.csv")
parts = pb.read_table("parts.csv")

print("선택 가능한 게임 목록:")
for g in group_table:
    names = []
    for row in game_table:
        if row["group"] == g["group"]:
            names.append(row["game"])
    print(" ", g["group"], "그룹 (", g["name"], "):", ", ".join(names))

game = None
while game is None:
    name = input("원하는 게임 이름을 입력하세요: ").strip()
    game = pb.find_game(name, game_table)
    if game is None:
        print("목록에 없는 게임입니다. 다시 입력해 주세요.")

budget = 0
while budget <= 0:
    text = input("예산을 숫자로 입력하세요 (예: 1500000): ").strip()
    text = text.replace(",", "")
    if text.isdigit():
        budget = int(text)
    if budget <= 0:
        print("0보다 큰 숫자를 입력해 주세요.")

group = pb.find_group(game["group"], group_table)
builds = pb.make_all_builds(parts, group)
best = pb.pick_best(builds, budget)

print()
print(game["game"], "->", group["group"], "그룹 (", group["name"], ") / 예산:", budget, "원")

if len(builds) == 0:
    print("이 게임을 실행할 수 있는 부품 조합이 없습니다.")
elif best is None:
    print("예산이 부족합니다. 최소", pb.cheapest_price(builds), "원이 필요합니다.")
else:
    pb.show_build(best, budget, group)