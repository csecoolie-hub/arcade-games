import os
import time
import random
import msvcrt

WIDTH = 76
HEIGHT = 28

LANES = [17, 28, 39, 50, 61]
PLAYER_Y = 23

BASE_FRAME_TIME = 0.055

ACCELERATION = 0.10
DECELERATION = 0.025
BRAKE_POWER = 0.30

NITRO_BOOST = 5.0
NITRO_DURATION = 1.2
NITRO_COST = 25


BIKES = {
    "starter": {
        "name": "STREET 100",
        "max_speed": 8.0,
        "nitro": 100
    },

    "sport": {
        "name": "SPORT 250",
        "max_speed": 10.0,
        "nitro": 120
    },

    "beast": {
        "name": "DEVIL 500",
        "max_speed": 12.0,
        "nitro": 150
    }
}


LEVELS = [

    {
        "name": "LEVEL 1 - FIRST RIDE",
        "distance": 500,
        "traps": []
    },

    {
        "name": "LEVEL 2 - FAKE FINISH",
        "distance": 700,
        "traps": [
            {
                "type": "fake_finish",
                "at": 550
            }
        ]
    },

    {
        "name": "LEVEL 3 - WRONG LANE",
        "distance": 850,
        "traps": [
            {
                "type": "lane_trap",
                "at": 400,
                "lane": 2
            }
        ]
    },

    {
        "name": "LEVEL 4 - SLOW DOWN",
        "distance": 1000,
        "traps": [
            {
                "type": "speed_trap",
                "at": 650
            }
        ]
    },

    {
        "name": "LEVEL 5 - DISAPPEARING ROAD",
        "distance": 1150,
        "traps": [
            {
                "type": "disappear_lane",
                "at": 600,
                "lane": 1
            }
        ]
    },

    {
        "name": "LEVEL 6 - TRAFFIC TRICK",
        "distance": 1300,
        "traps": [
            {
                "type": "traffic_switch",
                "at": 700
            }
        ]
    },

    {
        "name": "LEVEL 7 - NITRO TRAP",
        "distance": 1450,
        "traps": [
            {
                "type": "nitro_trap",
                "at": 800
            }
        ]
    },

    {
        "name": "LEVEL 8 - DOUBLE TRAP",
        "distance": 1600,
        "traps": [
            {
                "type": "lane_trap",
                "at": 500,
                "lane": 3
            },
            {
                "type": "fake_finish",
                "at": 1200
            }
        ]
    },

    {
        "name": "LEVEL 9 - EVERYTHING",
        "distance": 1800,
        "traps": [
            {
                "type": "disappear_lane",
                "at": 500,
                "lane": 1
            },
            {
                "type": "speed_trap",
                "at": 900
            },
            {
                "type": "traffic_switch",
                "at": 1250
            }
        ]
    },

    {
        "name": "LEVEL 10 - TRAFFIC DEVIL",
        "distance": 2200,
        "traps": [
            {
                "type": "fake_finish",
                "at": 900
            },
            {
                "type": "lane_trap",
                "at": 1200,
                "lane": 2
            },
            {
                "type": "nitro_trap",
                "at": 1600
            },
            {
                "type": "fake_finish",
                "at": 1950
            }
        ]
    }
]


def clear():
    os.system("cls")


def clear_keyboard_buffer():

    while msvcrt.kbhit():
        msvcrt.getch()


def read_key():

    if not msvcrt.kbhit():
        return None

    key = msvcrt.getch()

    if key in (b'\x00', b'\xe0'):

        if msvcrt.kbhit():
            msvcrt.getch()

        return None

    try:
        return key.decode("ascii").lower()

    except UnicodeDecodeError:
        return None


def show_invalid():

    clear_keyboard_buffer()

    clear()

    print()
    print("INVALID COMMAND")
    print()
    print("A       = Steer Left")
    print("D       = Steer Right")
    print("W       = Accelerate")
    print("S       = Brake")
    print("SPACE   = Nitro")
    print("R       = Restart")
    print("Q       = Quit")
    print()
    print("Continuing...")

    time.sleep(1.0)

    clear_keyboard_buffer()


def vehicle_art(vehicle_type):

    if vehicle_type == "car":

        return [
            "  ___  ",
            " /___\\ ",
            "|     |",
            " \\___/ "
        ]

    if vehicle_type == "truck":

        return [
            " _____ ",
            "|#####|",
            "|#####|",
            "|_____ |"
        ]

    return [
        "  /\\   ",
        " /██\\  ",
        "  ██   ",
        " /  \\  "
    ]


def spawn_vehicle():

    return {
        "lane": random.randrange(len(LANES)),
        "y": -5,
        "type": random.choice(
            ["car", "car", "truck", "bike"]
        ),
        "speed": random.uniform(
            0.55,
            1.0
        ),
        "passed": False
    }


def spawn_coin():

    return {
        "lane": random.randrange(len(LANES)),
        "y": -1
    }


def draw(
    level,
    player_lane,
    traffic,
    coins,
    distance,
    score,
    speed,
    nitro,
    deaths,
    active_traps,
    fake_finish,
    nitro_active
):

    clear()

    print("+" + "=" * (WIDTH - 2) + "+")

    print(
        "|" +
        "TRAFFIC DEVIL".center(WIDTH - 2) +
        "|"
    )

    print(
        "|" +
        level["name"].center(WIDTH - 2) +
        "|"
    )

    print("+" + "=" * (WIDTH - 2) + "+")

    if nitro_active:
        nitro_text = "NITRO BURST!"
    else:
        nitro_text = ""

    print(
        f" SCORE: {score:<7}"
        f" DIST: {int(distance):<5}m"
        f" SPEED: {int(speed):<3}"
        f" NITRO: {int(nitro):<3}"
        f" {nitro_text}"
    )

    print()

    screen = [
        [" "] * WIDTH
        for _ in range(HEIGHT)
    ]

    road_left = 8
    road_right = 69

    road_offset = int(distance * 0.7)

    for y in range(HEIGHT):

        screen[y][road_left] = "|"
        screen[y][road_right] = "|"

        for divider in [22, 33, 44, 55]:

            if (y + road_offset) % 4 < 2:
                screen[y][divider] = ":"

    for trap in active_traps:

        if trap["type"] == "disappear_lane":

            if trap["active"]:

                x = LANES[trap["lane"]]

                for y in range(
                    HEIGHT - 5,
                    HEIGHT
                ):
                    screen[y][x] = " "

        elif trap["type"] == "lane_trap":

            if trap["active"]:

                x = LANES[trap["lane"]]

                for y in range(
                    HEIGHT - 8,
                    HEIGHT - 3
                ):
                    screen[y][x] = "^"

        elif trap["type"] == "speed_trap":

            if trap["active"]:

                for x in range(
                    road_left + 2,
                    road_right
                ):
                    screen[HEIGHT - 7][x] = "="

    for coin in coins:

        y = int(coin["y"])

        if 0 <= y < HEIGHT:

            x = LANES[coin["lane"]]

            screen[y][x] = "$"

    for vehicle in traffic:

        y = int(vehicle["y"])
        x = LANES[vehicle["lane"]]

        art = vehicle_art(
            vehicle["type"]
        )

        for i, row in enumerate(art):

            yy = y + i

            if 0 <= yy < HEIGHT:

                for j, char in enumerate(row):

                    xx = x + j - 3

                    if 0 <= xx < WIDTH:
                        screen[yy][xx] = char

    player_x = LANES[player_lane]

    player_art = [
        "   /\\   ",
        "  /██\\  ",
        "   ██   ",
        "  /██\\  ",
        "   ██   "
    ]

    for i, row in enumerate(player_art):

        y = PLAYER_Y + i

        if y < HEIGHT:

            for j, char in enumerate(row):

                x = player_x + j - 4

                if 0 <= x < WIDTH:
                    screen[y][x] = char

    for row in screen:

        print(
            "|" +
            "".join(row)[:WIDTH - 2] +
            "|"
        )

    print(
        "+" +
        "=" * (WIDTH - 2) +
        "+"
    )

    if fake_finish:

        print(
            " " * 25 +
            "FINISH?"
        )

    else:

        print()

    print(
        "A/D = Steer | "
        "W = Accelerate | "
        "S = Brake | "
        "SPACE = Nitro | "
        "R = Restart | "
        "Q = Quit"
    )


def activate_traps(
    level,
    distance,
    active_traps
):

    for trap in active_traps:

        if (
            not trap["active"]
            and distance >= trap["at"]
        ):

            trap["active"] = True


def collision(
    player_lane,
    traffic
):

    for vehicle in traffic:

        if abs(
            vehicle["y"] -
            PLAYER_Y
        ) < 4:

            if (
                vehicle["lane"] ==
                player_lane
            ):
                return True

    return False


def near_miss(
    player_lane,
    traffic
):

    bonus = 0

    for vehicle in traffic:

        if not vehicle["passed"]:

            if abs(
                vehicle["y"] -
                PLAYER_Y
            ) < 5:

                if (
                    vehicle["lane"] !=
                    player_lane
                ):

                    bonus += 50
                    vehicle["passed"] = True

    return bonus


def game_over(
    score,
    distance,
    deaths
):

    clear()

    print()
    print(
        "+" +
        "=" * 55 +
        "+"
    )

    print(
        "|" +
        "CRASH!".center(55) +
        "|"
    )

    print(
        "+" +
        "=" * 55 +
        "+"
    )

    print()
    print(
        "Score    :",
        score
    )

    print(
        "Distance :",
        int(distance),
        "m"
    )

    print(
        "Deaths   :",
        deaths
    )

    print()
    print("N = Retry Level")
    print("Q = Quit")
    print()

    clear_keyboard_buffer()

    while True:

        key = read_key()

        if key == "n":

            return "restart"

        if key == "q":

            return "quit"

        if key is not None:

            show_invalid()


def run_level(
    level,
    bike,
    deaths
):

    player_lane = 2

    distance = 0.0
    score = 0

    speed = 1.0

    nitro = bike["nitro"]

    nitro_active = False
    nitro_timer = 0.0

    traffic = []
    coins = []

    active_traps = []

    for trap in level["traps"]:

        active_traps.append({
            "type": trap["type"],
            "at": trap["at"],
            "lane": trap.get(
                "lane",
                0
            ),
            "active": False
        })

    spawn_timer = 0
    coin_timer = 0

    fake_finish = False
    fake_finish_triggered = False

    while True:

        activate_traps(
            level,
            distance,
            active_traps
        )

        for trap in active_traps:

            if (
                trap["type"] ==
                "fake_finish"
                and trap["active"]
            ):

                fake_finish = True

        effective_speed = speed

        if nitro_active:

            effective_speed += NITRO_BOOST

        draw(
            level,
            player_lane,
            traffic,
            coins,
            distance,
            score,
            effective_speed,
            nitro,
            deaths,
            active_traps,
            fake_finish,
            nitro_active
        )

        frame_start = time.time()

        accelerating = False
        braking = False

        while (
            time.time() -
            frame_start
            <
            BASE_FRAME_TIME
        ):

            key = read_key()

            if key is None:

                time.sleep(0.003)
                continue

            if key == "a":

                if player_lane > 0:
                    player_lane -= 1

            elif key == "d":

                if (
                    player_lane <
                    len(LANES) - 1
                ):
                    player_lane += 1

            elif key == "w":

                accelerating = True

            elif key == "s":

                braking = True

            elif key == " ":

                if (
                    nitro > 0
                    and not nitro_active
                ):

                    nitro_active = True
                    nitro_timer = NITRO_DURATION

                    nitro -= NITRO_COST

            elif key == "r":

                return (
                    "restart",
                    deaths
                )

            elif key == "q":

                return (
                    "quit",
                    deaths
                )

            else:

                show_invalid()

        if accelerating:

            speed += ACCELERATION

        else:

            speed -= DECELERATION

        if braking:

            speed -= BRAKE_POWER

        speed = max(
            1.0,
            min(
                speed,
                bike["max_speed"]
            )
        )

        if nitro_active:

            nitro_timer -= BASE_FRAME_TIME

            if nitro_timer <= 0:

                nitro_active = False

        if (
            nitro <
            bike["nitro"]
            and not nitro_active
        ):

            nitro += 0.08

        effective_speed = speed

        if nitro_active:

            effective_speed += NITRO_BOOST

        movement = (
            effective_speed *
            0.30
        )

        distance += movement

        spawn_timer += 1
        coin_timer += 1

        spawn_limit = max(
            10,
            30 - int(
                effective_speed * 1.5
            )
        )

        if spawn_timer >= spawn_limit:

            vehicle = spawn_vehicle()

            if not any(
                v["lane"] ==
                vehicle["lane"]
                and abs(
                    v["y"] -
                    vehicle["y"]
                ) < 5
                for v in traffic
            ):

                traffic.append(
                    vehicle
                )

            spawn_timer = 0

        if coin_timer >= 25:

            coins.append(
                spawn_coin()
            )

            coin_timer = 0

        for vehicle in traffic:

            vehicle["y"] += (
                movement *
                vehicle["speed"]
            )

        for coin in coins:

            coin["y"] += movement

        for trap in active_traps:

            if (
                trap["type"] ==
                "lane_trap"
                and trap["active"]
            ):

                if (
                    trap["lane"] ==
                    player_lane
                    and abs(
                        distance -
                        trap["at"]
                    ) < 12
                ):

                    deaths += 1

                    draw(
                        level,
                        player_lane,
                        traffic,
                        coins,
                        distance,
                        score,
                        effective_speed,
                        nitro,
                        deaths,
                        active_traps,
                        fake_finish,
                        nitro_active
                    )

                    print()
                    print(
                        "WRONG LANE!"
                    )

                    time.sleep(1)

                    return (
                        "restart",
                        deaths
                    )

            elif (
                trap["type"] ==
                "disappear_lane"
                and trap["active"]
            ):

                if (
                    trap["lane"] ==
                    player_lane
                    and abs(
                        distance -
                        trap["at"]
                    ) < 15
                ):

                    deaths += 1

                    draw(
                        level,
                        player_lane,
                        traffic,
                        coins,
                        distance,
                        score,
                        effective_speed,
                        nitro,
                        deaths,
                        active_traps,
                        fake_finish,
                        nitro_active
                    )

                    print()
                    print(
                        "THE ROAD DISAPPEARED!"
                    )

                    time.sleep(1)

                    return (
                        "restart",
                        deaths
                    )

            elif (
                trap["type"] ==
                "speed_trap"
                and trap["active"]
            ):

                if (
                    abs(
                        distance -
                        trap["at"]
                    ) < 12
                    and speed > 6
                ):

                    deaths += 1

                    draw(
                        level,
                        player_lane,
                        traffic,
                        coins,
                        distance,
                        score,
                        effective_speed,
                        nitro,
                        deaths,
                        active_traps,
                        fake_finish,
                        nitro_active
                    )

                    print()
                    print(
                        "TOO FAST! BRAKE!"
                    )

                    time.sleep(1)

                    return (
                        "restart",
                        deaths
                    )

            elif (
                trap["type"] ==
                "nitro_trap"
                and trap["active"]
            ):

                if (
                    abs(
                        distance -
                        trap["at"]
                    ) < 15
                    and nitro_active
                ):

                    speed = max(
                        2,
                        speed - 2
                    )

        if collision(
            player_lane,
            traffic
        ):

            deaths += 1

            result = game_over(
                score,
                distance,
                deaths
            )

            if result == "quit":

                return (
                    "quit",
                    deaths
                )

            return (
                "restart",
                deaths
            )

        score += int(
            effective_speed
        )

        score += near_miss(
            player_lane,
            traffic
        )

        for coin in coins[:]:

            if (
                abs(
                    coin["y"] -
                    PLAYER_Y
                ) < 3
                and coin["lane"] ==
                player_lane
            ):

                score += 100
                coins.remove(coin)

        traffic = [
            v for v in traffic
            if v["y"] <
            HEIGHT + 5
        ]

        coins = [
            c for c in coins
            if c["y"] <
            HEIGHT
        ]

        if (
            distance >=
            level["distance"]
        ):

            fake_traps = [
                t for t in active_traps
                if t["type"] ==
                "fake_finish"
                and t["at"] <=
                level["distance"]
            ]

            if (
                fake_traps
                and not fake_finish_triggered
            ):

                fake_finish_triggered = True

                fake_finish = False

                distance += 100

                clear()

                print()
                print(
                    "YOU REACHED THE FINISH!"
                )

                print()
                print(
                    "..."
                )

                time.sleep(0.7)

                print()
                print(
                    "NOPE."
                )

                print()
                print(
                    "KEEP RIDING."
                )

                time.sleep(1)

                continue

            return (
                "complete",
                deaths
            )


def level_complete(
    level,
    score,
    deaths
):

    clear()

    print()
    print(
        "+" +
        "=" * 55 +
        "+"
    )

    print(
        "|" +
        "LEVEL COMPLETE".center(55) +
        "|"
    )

    print(
        "+" +
        "=" * 55 +
        "+"
    )

    print()
    print(
        level["name"]
    )

    print()
    print(
        "Score  :",
        score
    )

    print(
        "Deaths :",
        deaths
    )

    print()
    print(
        "N = Next Level"
    )

    print(
        "Q = Quit"
    )

    print()

    clear_keyboard_buffer()

    while True:

        key = read_key()

        if key == "n":

            return "next"

        if key == "q":

            return "quit"

        if key is not None:

            show_invalid()


def main():

    bike = BIKES["starter"]

    level_index = 0
    deaths = 0

    while True:

        level = LEVELS[
            level_index
        ]

        result, deaths = run_level(
            level,
            bike,
            deaths
        )

        if result == "quit":

            clear()

            print()
            print(
                "THANKS FOR RIDING "
                "TRAFFIC DEVIL."
            )

            print()

            return

        if result == "restart":

            continue

        if result == "complete":

            score = int(
                level["distance"] *
                10
            )

            result = level_complete(
                level,
                score,
                deaths
            )

            if result == "quit":

                clear()

                print(
                    "Thanks for playing!"
                )

                return

            level_index += 1

            if (
                level_index >=
                len(LEVELS)
            ):

                clear()

                print()
                print(
                    "+" +
                    "=" * 55 +
                    "+"
                )

                print(
                    "|" +
                    "TRAFFIC DEVIL "
                    "DEFEATED".center(55) +
                    "|"
                )

                print(
                    "+" +
                    "=" * 55 +
                    "+"
                )

                print()
                print(
                    "You completed "
                    "all 10 levels!"
                )

                print()
                print(
                    "N = Play Again"
                )

                print(
                    "Q = Quit"
                )

                print()

                clear_keyboard_buffer()

                while True:

                    key = read_key()

                    if key == "n":

                        level_index = 0
                        deaths = 0

                        break

                    if key == "q":

                        return

                    if key is not None:

                        show_invalid()


if __name__ == "__main__":
    main()

