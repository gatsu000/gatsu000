"""Render both daily sections from one in-memory calendar."""

from scripts import city, fetch, projects


def main():
    snapshot = fetch.fetch()
    names = projects.repositories()
    city.save(snapshot)
    projects.refresh(snapshot, names)


if __name__ == "__main__":
    main()
