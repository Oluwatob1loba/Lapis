<script>
  // Every exported data file with size and date. Short first version.
  let { manifest } = $props();
  let files = $derived(manifest?.files || []);

  function size(bytes) {
    if (bytes >= 1048576) return (bytes / 1048576).toFixed(2) + " MB";
    if (bytes >= 1024) return (bytes / 1024).toFixed(1) + " KB";
    return bytes + " B";
  }
</script>

<div class="ref-page">
  <p class="small">Reference</p>
  <h1>Take the data</h1>
  <p class="lede">
    Every exported file, with its size, date and what it holds. Use it with your own model or chart. The code and the
    docs are under the MIT licence; the data stays under each owner's terms.
  </p>

  <div class="table-wrap">
    <table class="data">
      <thead>
        <tr>
          <th scope="col">File</th>
          <th scope="col">What it holds</th>
          <th scope="col" class="num">Size</th>
          <th scope="col">Generated</th>
        </tr>
      </thead>
      <tbody>
        {#each files as f (f.file)}
          <tr>
            <td><a href={"./data/" + f.file} download>{f.file}</a></td>
            <td>{f.description}</td>
            <td class="num">{size(f.bytes)}</td>
            <td>{String(f.generated_at || "").replace("T", " ").replace("Z", " UTC")}</td>
          </tr>
        {/each}
      </tbody>
    </table>
  </div>
  <p class="small">{manifest?.note || ""}</p>
</div>
