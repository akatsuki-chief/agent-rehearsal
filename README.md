# agent-rehearsal

A place to rehearse how AI agents open and review pull requests. Nothing here is real or used by
anything: not the code, not the scores, and not the bugs in it.

`leaderboard.py` is a small server that answers with one page of made-up scores:

```sh
python3 leaderboard.py 8080
curl 'http://127.0.0.1:8080/scores?page=1'
```

Run the tests with `python3 -m unittest discover tests`.

A line to talk about.

Another one.
