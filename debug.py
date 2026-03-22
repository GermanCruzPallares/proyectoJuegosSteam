import requests

token = "eyAidHlwIjogIkpXVCIsICJhbGciOiAiRWREU0EiIH0.eyAiaXNzIjogInI6MDAwMl8yN0UzNzcyOF8xQ0E1RiIsICJzdWIiOiAiNzY1NjExOTgyNjEzMDgxMTciLCAiYXVkIjogWyAid2ViOnN0b3JlIiBdLCAiZXhwIjogMTc3NDI4MjM0NSwgIm5iZiI6IDE3NjU1NTUwNDksICJpYXQiOiAxNzc0MTk1MDQ5LCAianRpIjogIjAwMEZfMjdFMzc3MjdfREQ2MUYiLCAib2F0IjogMTc3NDE5NTA0OSwgInJ0X2V4cCI6IDE3OTI0NTIyMzcsICJwZXIiOiAwLCAiaXBfc3ViamVjdCI6ICI3OS4xMTIuMjAuMTMwIiwgImlwX2NvbmZpcm1lciI6ICI3OS4xMTIuMjAuMTMwIiB9.CcpccGK0FG1rysP7hn42hQ2QP1vJuId5U2HaNzifdjCgElTvNlEc-Mk3mg2tuq9daJv6I3APVvnFrJ9p-IFPBw"

url = "https://api.steampowered.com/IFamilyGroupsService/GetSharedLibraryApps/v1/"
params = {
    "access_token": token,
    "family_groupid": 0,
    "include_own": "true",
    "include_excluded": "true",
    "include_free": "true",
    "include_non_games": "false"
}

try:
    res = requests.get(url, params=params)
    if res.status_code == 200:
        apps = res.json().get("response", {}).get("apps", [])
        if apps:
            print("SAMPLE APP 0:", apps[0])
            print("SAMPLE APP -1:", apps[-1])
            # Find an app that has an owner_steamid
            for a in apps:
                if 'owner_steamid' in a or 'owner' in a:
                    print("APP WITH OWNER INFO:", a)
                    break
        else:
            print("No apps returned.")
    else:
        print("Error code:", res.status_code)
        print("Error text:", res.text)
except Exception as e:
    print("Exception:", e)
