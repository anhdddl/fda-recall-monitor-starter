# FDA Class I food recall digest with Python

A small starter for food-import, distribution, and quality assurance teams that want a JSON digest of recent Class I food recall records. It calls the [FDA Recalls & Enforcement Monitor on Apify](https://apify.com/longpcvn/fda-recalls-safety-monitor), which queries the public openFDA enforcement API. This project is not affiliated with the FDA.

## Quick start

Requires Python 3. No packages to install.

```sh
python3 fda-food-class-i-digest.py
```

The default command prints the input JSON. It does not call the API or incur a charge. To run the Actor, supply your own Apify token through your environment or secret manager, then run:

```sh
python3 fda-food-class-i-digest.py --run > recalls.json
```

It requests up to 10 Class I food recall records and sets a $0.02 per-run charge cap. See the [Actor listing](https://apify.com/longpcvn/fda-recalls-safety-monitor) for current pricing and the full input options. Each run has a separate cap; the starter does not schedule runs or retry a failed request. Never commit your token.

## What comes back

A JSON array with one object per result. Useful fields include `recallNumber`, `recallingFirm`, `productDescription`, `reasonForRecall`, `distributionPattern`, `reportDate`, and `status`. Use the recall number and product details to cross-check the [official FDA notices](https://www.fda.gov/safety/recalls-market-withdrawals-safety-alerts).

Recent records are not necessarily new since your last run. This starter does not deduplicate records, send alerts, or guarantee complete coverage. An empty result is not a safety clearance. If the request times out, check Apify Runs before retrying.
