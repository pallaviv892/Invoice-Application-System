import { useState, useEffect, useCallback } from "react";
import API from "../api";
import "../styles/Invoices.css";
import { useNavigate } from "react-router-dom";
function Invoices() {

  const emptyForm = {
    invoice_number: "",
    customer_name: "",
    customer_email: "",
    product_name: "",
    quantity: "",
    unit_price: "",
    tax_percentage: "",
    discount_percentage: "",
    issue_date: "",
    due_date: "",
    payment_method: "N/A",
    status: "Pending",
  };
  const [importFile, setImportFile] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [invoices, setInvoices] = useState([]);
  const [search, setSearch] = useState("");
  const [editingId, setEditingId] = useState(null);
  const [showForm, setShowForm] = useState(false);
  
  const navigate = useNavigate();
  // fetch invoices
  const fetchInvoices = useCallback(async () => {
    try {
      const res = await API.get(`/my-invoices?search=${search}`);
      setInvoices(res.data);
    } catch (err) {
      console.log(err);
      alert("Fetch Failed ❌");
    }
  }, [search]);

  useEffect(() => {
    fetchInvoices();
  }, [fetchInvoices]);

  
  const handleChange = (e) => {
    setForm({
      ...form,
      [e.target.name]: e.target.value,
    });
  };

  // create invoice
  const createInvoice = async () => {
    try {
      await API.post("/create-invoice", {
        ...form,
        quantity: Number(form.quantity),
        unit_price: Number(form.unit_price),
        tax_percentage: Number(form.tax_percentage),
        discount_percentage: Number(form.discount_percentage),
      });

      alert("Invoice Created ✅");
      setForm(emptyForm);
      setShowForm(false);
      fetchInvoices();
    } catch {
      alert("Create Failed ❌");
    }
  };

  // edit invoice
  const editInvoice = (invoice) => {
    setEditingId(invoice.id);
    setShowForm(true);

    setForm({
      invoice_number: invoice.invoice_number,
      customer_name: invoice.customer_name,
      customer_email: invoice.customer_email,
      product_name: invoice.product_name,
      quantity: invoice.quantity,
      unit_price: invoice.unit_price,
      tax_percentage: invoice.tax_percentage,
      discount_percentage: invoice.discount_percentage,
      issue_date: invoice.issue_date,
      due_date: invoice.due_date,
      payment_method: invoice.payment_method,
      status: invoice.status,
    });

    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  // update invoice
  const updateInvoice = async () => {
    try {
      await API.put(`/update-invoice/${editingId}`, {
        ...form,
        quantity: Number(form.quantity),
        unit_price: Number(form.unit_price),
        tax_percentage: Number(form.tax_percentage),
        discount_percentage: Number(form.discount_percentage),
      });

      alert("Invoice Updated ✅");
      setEditingId(null);
      setForm(emptyForm);
      setShowForm(false);
      fetchInvoices();
    } catch {
      alert("Update Failed ❌");
    }
  };

  // delete invoice
 const deleteInvoice = async (id) => {
  try {
    await API.delete(`/invoices/delete-invoice/${id}`);
    alert("Deleted successfully");
    fetchInvoices();
  } catch (err) {
    console.error(err.response?.data);
    alert("Delete failed");
  }
};

  // view invoice
const viewInvoice = (id) => {
  navigate(`/invoice-view/${id}`);
};

  // send invoice
  const sendInvoice = async (id) => {
    const email = prompt("Enter email to send invoice:");
    if (!email) return;

    try {
      await API.post(`/send-invoice/${id}?email=${email}`);
      alert("Invoice Sent Successfully ✅");
    } catch {
      alert("Send Failed ❌");
    }
  };

  // download single invoice
  const downloadInvoice = async (id) => {
    try {
      const res = await API.get(`/download-invoice/${id}`, {
        responseType: "blob",
      });

      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", `invoice_${id}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch {
      alert("Download Failed ❌");
    }
  };

  //download zip
  

const importInvoices = async () => {
  if (!importFile) {
    alert("Please select an Excel file");
    return;
  }

  const formData = new FormData();
  formData.append("file", importFile);

  try {
    await API.post("/import-invoices", formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });

    alert("Excel Imported Successfully ✅");
    setImportFile(null);
    fetchInvoices();
  } catch {
    alert("Import Failed ❌");
  }
};

  return (
    <div className="invoice-container">

      
      <div className="header-row">
        <h2>Invoice Management</h2>

        <input
          className="search-input"
          placeholder="Search by name, email..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />

        <button
          className="create-btn-top"
          onClick={() => {
            setShowForm(!showForm);
            setEditingId(null);
            setForm(emptyForm);
          }}
        >
          + Create Invoice
        </button>
        
        <input
          type="file"
          accept=".xlsx,.xls"
          onChange={(e) => setImportFile(e.target.files[0])}
          style={{ display: "none" }}
          id="excelUpload"
        />

        <label htmlFor="excelUpload" className="import-btn">
          Import Excel
        </label>

        <button className="upload-btn" onClick={importInvoices}>
          Upload
        </button>

        <div className="download-wrapper">
          <button
  className="download-main-btn"
  onClick={async () => {
    try {
      const res = await API.get("/download-invoices/zip", {
        responseType: "blob",
      });

      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", "invoices.zip");
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch {
      alert("ZIP Download Failed ❌");
    }
  }}
>
  Download ZIP
</button>
        </div>
      </div>
      {showForm && (
        <div className="form-card">
          <h3>{editingId ? "Edit Invoice" : "Create Invoice"}</h3>

          <div className="form-grid">
            <input name="invoice_number" placeholder="Invoice No" value={form.invoice_number} onChange={handleChange} />
            <input name="customer_name" placeholder="Customer Name" value={form.customer_name} onChange={handleChange} />
            <input name="customer_email" placeholder="Customer Email" value={form.customer_email} onChange={handleChange} />
            <input name="product_name" placeholder="Product Name" value={form.product_name} onChange={handleChange} />
            <input name="quantity" type="number" placeholder="Quantity" value={form.quantity} onChange={handleChange} />
            <input name="unit_price" type="number" placeholder="Unit Price" value={form.unit_price} onChange={handleChange} />
            <input name="tax_percentage" type="number" placeholder="Tax %" value={form.tax_percentage} onChange={handleChange} />
            <input name="discount_percentage" type="number" placeholder="Discount %" value={form.discount_percentage} onChange={handleChange} />
            <input name="issue_date" type="date" value={form.issue_date} onChange={handleChange} />
            <input name="due_date" type="date" value={form.due_date} onChange={handleChange} />
          </div>
            <select name="status" value={form.status} onChange={handleChange}>
              <option value="Pending">Pending</option>
              <option value="Paid">Paid</option>
              <option value="Overdue">Overdue</option>
            </select>

          
            <select name="payment_method" value={form.payment_method} onChange={handleChange}>
              <option value="N/A">N/A</option>
              <option value="Cash">Cash</option>
              <option value="UPI">UPI</option>
              <option value="Card">Card</option>
              <option value="Bank Transfer">Bank Transfer</option>
            </select>
          

          <div className="button-row">
            <button className="save-btn" onClick={editingId ? updateInvoice : createInvoice}>
              {editingId ? "Update Invoice" : "Save Invoice"}
            </button>
          </div>
        </div>
      )}

      
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Client</th>
            <th>Email</th>
            <th>Issue</th>
            <th>Due</th>
            <th>Total</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>

        <tbody>
          {invoices.map((inv) => (
            <tr key={inv.id}>
              <td>{inv.id}</td>
              <td>{inv.customer_name}</td>
              <td>{inv.customer_email}</td>
              <td>{inv.issue_date}</td>
              <td>{inv.due_date}</td>
              <td><strong>₹{inv.total_amount?.toFixed(2)}</strong></td>
              <td>{inv.status}</td>
              <td className="action-cell">
               <button className="btn view" onClick={() => viewInvoice(inv.id)}>View</button>
               <button className="btn edit" onClick={() => editInvoice(inv)}>Edit</button>
               <button className="btn send" onClick={() => sendInvoice(inv.id)}>Send</button>
               <button className="btn download" onClick={() => downloadInvoice(inv.id)}>Download</button>
                <button className="btn delete" onClick={() => deleteInvoice(inv.id)}>Delete</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

    </div>
  );
}

export default Invoices;