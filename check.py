# check.py : 견적 계산 함수들이 제대로 동작하는지 확인하는 테스트 파일
import pc_builder as pb

game_table = pb.read_table("games.csv")
group_table = pb.read_table("groups.csv")
parts = pb.read_table("parts.csv")


def get_group_by_game(game_name):
    game = pb.find_game(game_name, game_table)
    if game is None:
        return None
    return pb.find_group(game["group"], group_table)


# 1. 게임별 견적 생성 여부 확인
valid_game_count = 0
for game in game_table:
    group = pb.find_group(game["group"], group_table)
    builds = pb.make_all_builds(parts, group)
    if len(builds) > 0:
        valid_game_count += 1

print("견적이 만들어지는 게임 수:", valid_game_count, "/", len(game_table))

