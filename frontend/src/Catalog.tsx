import { useEffect, useState } from "react";
import { Notice } from "./components";

type Item = {product_sku:string; product_name:string; category:string; variant_sku:string;
  variant_name:string; unit:string; barcode:string; mrp_minor:number; purchase_minor:number;
  sell_minor:number; tax_class:string; has_image:boolean};
type Fields = {[K in Exclude<keyof Item, "has_image">]: string};
const initial: Fields = {product_sku:"",product_name:"",category:"",variant_sku:"",
  variant_name:"",unit:"each",barcode:"",mrp_minor:"0",purchase_minor:"0",
  sell_minor:"0",tax_class:"unclassified"};

export function Catalog() {
  const [items, setItems] = useState<Item[]>([]);
  const [fields, setFields] = useState<Fields>(initial);
  const [role, setRole] = useState("");
  const [csrf, setCsrf] = useState("");
  const [query, setQuery] = useState("");
  const [generateBarcode, setGenerateBarcode] = useState(false);
  const [imageSku, setImageSku] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  async function load() {
    try {
      const statusResponse = await fetch("/v1/identity/status", {cache:"no-store"});
      if (!statusResponse.ok) throw new Error();
      const status = await statusResponse.json();
      setRole(status.user?.role || ""); setCsrf(status.csrf_token || "");
      if (!status.user) {setItems([]); return;}
      const catalogResponse = await fetch("/v1/catalog", {cache:"no-store"});
      if (!catalogResponse.ok) throw new Error();
      const catalogItems:Item[] = (await catalogResponse.json()).items;
      setItems(catalogItems);
      if (!imageSku && catalogItems.length) setImageSku(catalogItems[0].product_sku);
    } catch {setError("The local catalogue is unavailable. Check the host and retry.");}
  }
  useEffect(() => {void load();}, []);

  function update(name:keyof Fields, value:string) {
    setFields(previous => ({...previous,[name]:value}));
  }
  async function save(event:React.FormEvent) {
    event.preventDefault(); setBusy(true); setError(""); setMessage("");
    try {
      const response = await fetch("/v1/catalog/items", {method:"POST",
        headers:{"Content-Type":"application/json","X-Pos-Csrf":csrf},
        body:JSON.stringify({...fields,generate_barcode:generateBarcode})});
      if (!response.ok) {
        setError(response.status === 409 ? "SKU, barcode or unit conflicts with an existing variant." :
          response.status === 422 ? "Check SKU, barcode, unit and whole minor-unit prices." :
            "The item could not be saved. Check your permission and try again."); return;
      }
      setMessage("Variant saved in the encrypted catalogue.");
      setFields(initial); setGenerateBarcode(false); await load();
    } catch {setError("The host did not confirm the save. Check the catalogue before retrying.");}
    finally {setBusy(false);}
  }

  async function importFile(file:File) {
    setBusy(true); setError(""); setMessage("");
    try {
      const response = await fetch("/v1/catalog/import", {method:"POST",
        headers:{"Content-Type":"text/csv","X-Pos-Csrf":csrf}, body:file});
      if (!response.ok) {
        const detail = (await response.json()).detail;
        setError(typeof detail === "string" ? detail : "The CSV could not be imported."); return;
      }
      const result = await response.json();
      setMessage(`${result.created} variants created, ${result.updated} updated.`);
      await load();
    } catch {setError("The host did not confirm the import. Check the catalogue before retrying.");}
    finally {setBusy(false);}
  }

  async function exportFile() {
    setError("");
    try {
      const response = await fetch("/v1/catalog/export", {cache:"no-store"});
      if (!response.ok) throw new Error();
      const url = URL.createObjectURL(await response.blob());
      const link = document.createElement("a"); link.href = url; link.download = "catalog.csv";
      document.body.append(link); link.click(); link.remove();
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch {setError("The catalogue export could not be downloaded.");}
  }

  async function imageAction(method:"PUT"|"DELETE", file?:File) {
    if (!imageSku) return;
    setBusy(true); setError(""); setMessage("");
    try {
      const response = await fetch(`/v1/catalog/products/${encodeURIComponent(imageSku)}/image`, {
        method, headers:{"X-Pos-Csrf":csrf,...(file ? {"Content-Type":file.type} : {})}, body:file
      });
      if (!response.ok) {
        setError(response.status === 413 ? "The image exceeds the size limit." :
          response.status === 422 || response.status === 415 ? "Use a valid PNG or JPEG image." :
            "The image could not be saved. Check your permission and try again."); return;
      }
      setMessage(method === "PUT" ? "Product image saved." : "Product image removed.");
      await load();
    } catch {setError("The host did not confirm the image change. Check the catalogue before retrying.");}
    finally {setBusy(false);}
  }

  if (!role) return <section className="card"><h2>Products</h2>
    <p>Sign in on the Overview page to view the local catalogue.</p>
    {error && <Notice error>{error}</Notice>}
    <button onClick={() => void load()}>Retry catalogue</button></section>;
  const editable = role === "owner" || role === "manager";
  const visible = items.filter(item => [item.product_sku,item.product_name,item.variant_sku,
    item.variant_name,item.barcode].some(value => value.toLowerCase().includes(query.toLowerCase())));
  return <>
    <section className="card" aria-labelledby="catalog-title">
      <div className="section-heading"><h2 id="catalog-title">Product catalogue</h2>
        <span className="pill">{items.length} variants</span></div>
      <p className="muted">Stored on this device. Prices use whole minor currency units. Tax classes are labels until tax rules are verified.</p>
      {error && <Notice error>{error}</Notice>}
      {message && <Notice>{message}</Notice>}
      <div className="setup-actions"><button type="button" onClick={() => void exportFile()}>Export CSV</button>
        <button type="button" onClick={() => void load()}>Refresh catalogue</button></div>
      {editable && <div><label htmlFor="catalog-import">Import catalogue CSV</label>
        <input id="catalog-import" type="file" accept=".csv,text/csv" disabled={busy}
          onChange={event => {const file=event.target.files?.[0];if(file) void importFile(file);
            event.target.value="";}}/>
        <p className="muted">Use the exported column order. Each import is atomic; existing SKUs update by variant SKU.</p></div>}
      <label htmlFor="catalog-search">Search products, SKUs or barcodes</label>
      <input id="catalog-search" value={query} onChange={event => setQuery(event.target.value)}/>
      {visible.length ? <ul className="basket">{visible.map(item => <li key={item.variant_sku}>
        {item.has_image && <img className="product-image"
          src={`/v1/catalog/products/${encodeURIComponent(item.product_sku)}/image`}
          alt={`${item.product_name} product`}/>}
        <div><strong>{item.product_name} · {item.variant_name}</strong>
          <span>{item.variant_sku} · {item.unit} · {item.barcode || "No barcode"} · Sell {item.sell_minor}</span></div>
      </li>)}</ul> : <p className="muted">No matching variants.</p>}
    </section>
    {editable && items.length > 0 && <section className="card"><h2>Product image</h2>
      <p className="muted">PNG or JPEG, up to 2 MiB. Images are resized and stored in the encrypted database.</p>
      <label htmlFor="catalog-image-product">Product</label>
      <select id="catalog-image-product" value={imageSku} onChange={event => setImageSku(event.target.value)}>
        {[...new Set(items.map(item => item.product_sku))].map(sku => <option key={sku}>{sku}</option>)}
      </select>
      <label htmlFor="catalog-image-file">Upload product image</label>
      <input id="catalog-image-file" type="file" accept="image/png,image/jpeg" disabled={busy}
        onChange={event => {const file=event.target.files?.[0];if(file) void imageAction("PUT",file);
          event.target.value="";}}/>
      <button type="button" disabled={busy} onClick={() => void imageAction("DELETE")}>Remove image</button>
    </section>}
    {editable && <section className="card"><h2>Add or update a variant</h2>
      <form onSubmit={event => void save(event)}><div className="setup-grid">
        {(["product_sku","product_name","category","variant_sku","variant_name","barcode",
          "mrp_minor","purchase_minor","sell_minor","tax_class"] as (keyof Fields)[]).map(name =>
          <div key={name}><label htmlFor={`catalog-${name}`}>{name.replaceAll("_"," ")}</label>
            <input id={`catalog-${name}`} required={!(["category","barcode"].includes(name))}
              disabled={name === "barcode" && generateBarcode}
              inputMode={name.endsWith("_minor") ? "numeric" : undefined}
              maxLength={name.endsWith("_minor") ? 9 : undefined}
              value={fields[name]} onChange={event => update(name,event.target.value)}/></div>)}
        <div><label htmlFor="catalog-unit">Unit</label><select id="catalog-unit" value={fields.unit}
          onChange={event => update("unit",event.target.value)}>
          {["each","kg","g","l","ml","m","cm"].map(unit => <option key={unit}>{unit}</option>)}
        </select></div>
        <div><label htmlFor="catalog-generate-barcode">Generate an internal barcode</label>
          <input id="catalog-generate-barcode" type="checkbox" checked={generateBarcode}
            onChange={event => {setGenerateBarcode(event.target.checked); if(event.target.checked) update("barcode","");}}/>
          <p className="muted">For this installation only; this is not a GS1 retail identifier.</p></div>
      </div><button className="primary" type="submit" disabled={busy}>Save variant</button></form>
    </section>}
  </>;
}
