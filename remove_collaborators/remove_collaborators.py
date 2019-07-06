from github import Github
import argparse
parser = argparse.ArgumentParser()
parser.add_argument('username', type=str)
parser.add_argument('password', type=str)
parser.add_argument('collaborator', type=int, default=0)
args = parser.parse_args()
username = args.username
password = args.password
collaborator = args.collaborator
g = Github(username, password)
for repo in g.get_user().get_repos():
    print(repo.name)
    owner = repo.owner.login
    self = g.get_user().login
    if owner == self:
        if repo.has_in_collaborators(collaborator):
            repo.remove_from_collaborators(collaborator)
