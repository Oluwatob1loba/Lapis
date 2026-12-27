<script>
  // Make your own: six steps, the file list and the test command. Short first version.
</script>

<div class="ref-page fork-page">
  <p class="small">Reference</p>
  <h1>Make your own</h1>
  <p class="lede">
    Take the desk to another country. The code and the docs are under the MIT licence; keep the copyright notice. The
    data stays under each owner's terms.
  </p>

  <h2>Six steps</h2>
  <ol class="fork-steps">
    <li>Copy the repository. Install the tools: <code>uv sync</code> for Python and <code>npm install</code> in <code>site</code>.</li>
    <li>Add your country code and its series in <code>config/series/&lt;CODE&gt;.toml</code>, with source, units, frequency and release cadence.</li>
    <li>Write its rules in <code>desk/rules.py</code> and register each trial before its first label.</li>
    <li>Add one object config per page in <code>config/objects/</code>, with the definition and the eight line templates.</li>
    <li>Add the source adapter in <code>desk/adapters.py</code> and map the legs in <code>desk/export.py</code>.</li>
    <li>Run the tests and build: <code>python -m desk.cli build</code>, <code>pytest</code>, then <code>cd site &amp;&amp; npm run build</code>.</li>
  </ol>

  <h2>Files to change</h2>
  <ul class="fork-files">
    <li><code>config/series/</code> &middot; series registry, one file per country</li>
    <li><code>config/objects/</code> &middot; one file per object page</li>
    <li><code>config/holidays.toml</code> &middot; release holidays</li>
    <li><code>desk/rules.py</code> &middot; rules and thresholds</li>
    <li><code>desk/adapters.py</code> &middot; source fetchers</li>
    <li><code>desk/export.py</code> &middot; legs and board cells</li>
    <li><code>tests/</code> &middot; the same checks on your country</li>
  </ul>

  <p class="small"><a href="#/method">How the desk works</a> &middot; <a href="#/export">Take the data</a></p>
</div>

<style>
  .fork-page h2 { margin: 18px 0 6px; font-size: 17px; font-weight: 600; }
  .fork-steps { margin: 4px 0; padding-left: 22px; }
  .fork-steps li { margin: 5px 0; max-width: 75ch; }
  .fork-files { margin: 4px 0; padding-left: 20px; }
  .fork-files li { margin: 3px 0; }
  code { font-family: var(--mono); font-size: 13px; }
</style>
