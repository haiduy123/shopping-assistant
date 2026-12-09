## Rewritten test conversations: lora

Rewrites by Qwen/Qwen2.5-7B-Instruct-AWQ: 315 customer messages, 403 rewrites generated, rejected by the filters: {'too_similar': 131, 'missing_protected': 26, 'new_number': 3}; used: 243, kept the original: 72, errors: 0.

Checked by hand: 16/20 rewrites keep the request and meaning [58.4, 91.9].

| set       | conversations correct |
|-----------|-----------------------|
| original  | 52/60 [75.8, 93.1]    |
| rewritten | 48/60 [68.2, 88.2]    |

Paired: 4 broken by the rewrites, 0 fixed, McNemar exact p = 0.125.

### Failures found by the rewrites (passed with the template wording, fail rewritten)

* **test-robustness-2** turn 0: failed ['product']
  * template: I'm interested in the FYHXele monitor
  * rewrite : I'm looking into getting the FYHXele monitor.
* **test-deep-dive-3** turn 4: failed ['tools', 'total']
  * template: apply FREESHIP please
  * rewrite : please apply FREE SHIPping
* **test-switching-4** turn 2: failed ['product']
  * template: also looking for a vacuum, how is the Dyson Ball vacuum?
  * rewrite : Also interested in a vacuum cleaner. How about the Dyson Ball model?
* **test-browsing-9** turn 2: failed ['product']
  * template: what about the 2nd one?
  * rewrite : What about the other option?
