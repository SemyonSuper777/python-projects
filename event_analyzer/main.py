def totals(events, users):
    return {user: sum(amount for owner, amount in events if owner == user)
            for user in users}

if __name__ == "__main__":
    print(totals([(1, 10), (2, 20), (1, 5)], [1, 2, 3]))
