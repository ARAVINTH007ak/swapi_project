import asyncio
import logging
import httpx

log = logging.getLogger(__name__)


async def _get(client: httpx.AsyncClient, url: str) -> dict | list:
    for attempt in range(3): #! Trying for maximum 3 times [0,1,2]
        try:
            r = await client.get(url, timeout=30)  #! ALL GGOD Return JSON
            r.raise_for_status()
            return r.json()
        except (httpx.HTTPError, httpx.TimeoutException) as exc:  #! If something went wrong (network issues or timeout)
            if attempt == 2: #! If last attempt give up
                raise
            log.warning("Retrying %s: %s", url, exc)
            await asyncio.sleep(2 ** attempt) #! sleep before asking the server agqin 


async def fetch_resource(client: httpx.AsyncClient, base_url: str, resource: str) -> list[dict]: #! For handling Pagination
    data = await _get(client, f"{base_url}/{resource}/")

    if isinstance(data, list): #! If flat we just send the data.
        return data

    results = list(data.get("results", []))
    next_url = data.get("next")
    while next_url: #! page = 1 ,2 ,3....
        page = await _get(client, next_url)
        results.extend(page.get("results", []))
        next_url = page.get("next")
    return results


async def fetch_all(base_url: str, resources: list[str]) -> dict[str, list[dict]]:
    async with httpx.AsyncClient(
        headers={"User-Agent": "swapi-tool/1.0"},
        follow_redirects=True,
    ) as client:
        tasks = {r: fetch_resource(client, base_url, r) for r in resources}
        raw = await asyncio.gather(*tasks.values(), return_exceptions=True)

    result = {}
    for resource, data in zip(tasks.keys(), raw):
        if isinstance(data, Exception):
            log.error("Failed to fetch %s: %s", resource, data)
        else:
            result[resource] = data
            log.info("  %-12s → %d records", resource, len(data))
    return result
