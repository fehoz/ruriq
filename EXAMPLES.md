# ruriq examples

Worked examples for ruriq: each one shows a small input with a bidi lint problem and the exact report it produces.

## Example 1

```
$ ruriq sample1.txt
ruriq: string 1: fix (bidi lint)
```

Exit status: 1.

## Example 2

```
$ ruriq sample2.txt
ruriq: string 2: ok (bidi lint)
```

Exit status: 0.

## Example 3

```
$ ruriq sample3.txt
ruriq: string 3: warn (bidi lint)
```

Exit status: 1.

