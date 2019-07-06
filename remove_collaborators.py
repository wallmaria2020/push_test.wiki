from github import Github
g = Github("your github username", "your password")
co = 'kudoshuntaro'
for repo in g.get_user().get_repos():
    print(repo.name)
    owner = repo.owner.login
    self = g.get_user().login
    if owner == self:
        if repo.has_in_collaborators(co):
            repo.remove_from_collaborators(co)
