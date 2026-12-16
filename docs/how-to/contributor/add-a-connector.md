# Add a connector

Write the code that reads a new kind of site. What a connector must do is in the [connector
contract](../../reference/connector-contract.md).

The [tutorial](../../tutorials/write-a-connector.md) walks through one. For a real connector, also:

- Save the pages it reads in its `tests/fixtures/`, with nothing personal in them: no names,
  emails or phone numbers. Until `almanac-collector capture`
  ([#20](https://github.com/swimblocks/swim-meet-almanac/issues/20)) exists, save each page
  from your browser and cut it down to what the tests need. Say in its README where each fixture came
  from and when.
- Test, at least: a normal page, an empty one, and a page it can't read, which must fail the
  run rather than return less.
- Write its `README.md`: its options, what it reads and what it doesn't, and a table of its
  fixtures.
- Add its tests to `testpaths` and its module to `known-first-party` in the root
  `pyproject.toml`, and add it to the [reference's list of connectors](../../reference/sources.md#connectors).
