
import streamlit as st
import pandas as pd
import plotly.express as px
import requests

# ----------------------------------
# CONFIGURATION
# ----------------------------------

# API_URL = "http://127.0.0.1:8000"
API_URL = "https://kots-qii8.onrender.com"

st.set_page_config(
    page_title="EmployeeHub | HR Dashboard",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------
# CUSTOM CSS
# ----------------------------------

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background-color: #F5F7FB;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111827 0%, #1E293B 100%);
    }

    [data-testid="stSidebar"] * {
        color: #F8FAFC;
    }

    .brand {
        font-size: 25px;
        font-weight: 800;
        color: white;
        padding: 15px 0 5px 0;
    }

    .brand-subtitle {
        color: #94A3B8;
        font-size: 12px;
        margin-bottom: 25px;
    }

    .page-title {
        font-size: 30px;
        font-weight: 800;
        color: #172554;
        margin-bottom: 2px;
    }

    .page-subtitle {
        color: #64748B;
        font-size: 14px;
        margin-bottom: 25px;
    }

    .metric-card {
        background: white;
        padding: 22px;
        border-radius: 15px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 3px 12px rgba(15, 23, 42, 0.04);
    }

    .metric-label {
        color: #64748B;
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
    }

    .metric-value {
        color: #172554;
        font-size: 30px;
        font-weight: 800;
        margin-top: 8px;
    }

    .section-card {
        background: white;
        padding: 20px;
        border-radius: 15px;
        border: 1px solid #E2E8F0;
    }

    .stButton > button {
        border-radius: 9px;
        font-weight: 600;
        min-height: 42px;
    }

    .stTextInput input, .stSelectbox div[data-baseweb="select"] {
        border-radius: 9px;
    }

    div[data-testid="stForm"] {
        background: white;
        padding: 20px;
        border-radius: 15px;
        border: 1px solid #E2E8F0;
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# ----------------------------------
# API FUNCTIONS
# ----------------------------------

def api_get(endpoint, params=None):
    response = requests.get(
        f"{API_URL}{endpoint}",
        params=params,
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def api_post(endpoint, payload):
    response = requests.post(
        f"{API_URL}{endpoint}",
        json=payload,
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def api_put(endpoint, payload):
    response = requests.put(
        f"{API_URL}{endpoint}",
        json=payload,
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def api_delete(endpoint):
    response = requests.delete(
        f"{API_URL}{endpoint}",
        timeout=10,
    )
    response.raise_for_status()
    return True


def load_employees():
    return api_get("/employees/")


# ----------------------------------
# COMMON UI FUNCTIONS
# ----------------------------------

def page_header(title, subtitle):
    st.markdown(
        f'<div class="page-title">{title}</div>'
        f'<div class="page-subtitle">{subtitle}</div>',
        unsafe_allow_html=True,
    )


def metric_card(label, value):
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
    """, unsafe_allow_html=True)


def get_employee_data():
    try:
        return load_employees()
    except requests.RequestException as error:
        st.error(f"Could not connect to FastAPI: {error}")
        return None


# ----------------------------------
# SIDEBAR NAVIGATION
# ----------------------------------

st.sidebar.markdown(
    '<div class="brand">👥 EmployeeHub</div>',
    unsafe_allow_html=True,
)

st.sidebar.markdown(
    '<div class="brand-subtitle">EMPLOYEE MANAGEMENT SYSTEM</div>',
    unsafe_allow_html=True,
)

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "All Employees",
        "Add Employee",
        "Update Employee",
        "Delete Employee",
    ],
)

st.sidebar.divider()



# ----------------------------------
# DASHBOARD
# ----------------------------------

if page == "Dashboard":

    page_header(
        "Dashboard Overview",
        "Monitor your employee information and workforce statistics.",
    )

    employees = get_employee_data()

    if employees is not None:

        df = pd.DataFrame(employees)

        if df.empty:
            st.info("No employee records found. Add your first employee.")
        else:
            total = len(df)

            active = (
                df["status"].eq("Active").sum()
                if "status" in df else 0
            )

            inactive = total - active

            departments = (
                df["company"].nunique()
                if "company" in df else 0
            )

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                metric_card("Total Employees", total)

            with col2:
                metric_card("Active Employees", active)

            with col3:
                metric_card("Inactive Employees", inactive)

            with col4:
                metric_card("company", departments)

            st.write("")

            left, right = st.columns(2)

            with left:
                st.markdown("### Department Distribution")

                dept_df = (
                    df["company"]
                    .value_counts()
                    .reset_index()
                )

                dept_df.columns = ["compnay", "Employees"]

                fig = px.pie(
                    dept_df,
                    names="company",
                    values="Employees",
                    hole=0.55,
                    title="Employees by Department",
                )

                fig.update_layout(
                    height=350,
                    paper_bgcolor="white",
                    plot_bgcolor="white",
                    margin=dict(t=50, b=10, l=10, r=10),
                )

                st.plotly_chart(fig, use_container_width=True)

            with right:
                st.markdown("### Employee Status")

                status_df = (
                    df["status"]
                    .value_counts()
                    .reset_index()
                )

                status_df.columns = ["Status", "Employees"]

                fig = px.bar(
                    status_df,
                    x="Status",
                    y="Employees",
                    color="Status",
                    text="Employees",
                    title="Active vs Inactive",
                )

                fig.update_layout(
                    height=350,
                    showlegend=False,
                    paper_bgcolor="white",
                    plot_bgcolor="white",
                    margin=dict(t=50, b=10, l=10, r=10),
                )

                st.plotly_chart(fig, use_container_width=True)

            st.markdown("### Recently Added Employees")

            display_columns = [
                col for col in [
                    "employee_code",
                    "full_name",
                    "email",
                    "company",
                    "department",
                    "status",
                ]
                if col in df.columns
            ]

            st.dataframe(
                df[display_columns].tail(5),
                use_container_width=True,
                hide_index=True,
            )


# ----------------------------------
# ALL EMPLOYEES
# ----------------------------------

elif page == "All Employees":

    page_header(
        "Employee Directory",
        "Search, filter and export employee records.",
    )

    employees = get_employee_data()

    if employees is not None:

        df = pd.DataFrame(employees)

        if df.empty:
            st.info("No employee records available.")
        else:
            search_col, dept_col, status_col = st.columns(3)

            with search_col:
                search = st.text_input(
                    "Search employee",
                    placeholder="Name or email...",
                )

            with dept_col:
                department = st.selectbox(
                    "Company",
                    ["All"] + sorted(
                        df["compnay"].dropna().unique().tolist()
                    ),
                )

            with status_col:
                status = st.selectbox(
                    "Employee Status",
                    ["All", "Active", "Inactive"],
                )

            filtered = df.copy()

            if search:
                filtered = filtered[
                    filtered["full_name"].str.contains(
                        search, case=False, na=False
                    )
                    | filtered["email"].str.contains(
                        search, case=False, na=False
                    )
                ]

            if department != "All":
                filtered = filtered[
                    filtered["department"] == department
                ]

            if status != "All":
                filtered = filtered[
                    filtered["status"] == status
                ]

            st.caption(f"Showing {len(filtered)} employee records")

            display_columns = [
                col for col in [
                    "id",
                    "full_name",
                    "email",
                    "phone",
                    "company",
                    "department",
                    "status",
                ]
                if col in filtered.columns
            ]

            st.dataframe(
                filtered[display_columns],
                use_container_width=True,
                hide_index=True,
            )

            csv = filtered[display_columns].to_csv(index=False)

            st.download_button(
                "⬇ Download Employee CSV",
                data=csv,
                file_name="employees.csv",
                mime="text/csv",
            )


# ----------------------------------
# ADD EMPLOYEE
# ----------------------------------

elif page == "Add Employee":

    page_header(
        "Add New Employee",
        "Enter employee information to create a new record.",
    )

    with st.form("add_employee_form"):

        st.markdown("### Personal Information")

        col1, col2 = st.columns(2)

        with col1:
            full_name = st.text_input("Full Name *")
            employee_code = st.text_input("Employee_code *")
            email = st.text_input("Email Address *")
            phone = st.text_input("Phone Number")
            

        with col2:
            company = st.selectbox(
                "Company*",
                [
                    "WOOYANG",
                    "DSC",
                    "DOOWANG"
                ],
            )
            department = st.selectbox(
                "Department *",
                [
                    "IT",
                    "HR",
                    "Finance",
                    "Marketing",
                    "Sales",
                    "Operations",
                    "Other",
                ],
            )

            status = st.selectbox(
                "Employee Status",
                ["Active", "Inactive"],
            )

        st.divider()

        st.markdown("### Payroll & Bank Identifiers")

        col3, col4 = st.columns(2)

        with col3:
            pfnumber = st.text_input("PF Number *")
            esi_number = st.text_input("ESI Number *")

        with col4:
            accountnumber = st.text_input("Bank Account Number *")
            ifsc_code = st.text_input("IFSC Code *")

        submitted = st.form_submit_button(
            "➕ Create Employee",
            use_container_width=True,
            type="primary",
        )

        if submitted:

            if not all([
                full_name.strip(),
                employee_code.strip(),
                email.strip(),
                company.strip(),
                department,
                pfnumber.strip(),
                esi_number.strip(),
                accountnumber.strip(),
                ifsc_code.strip(),
            ]):
                st.error("Please fill in all required fields.")

            elif "@" not in email:
                st.error("Please enter a valid email address.")

            else:
                payload = {
                    "full_name": full_name.strip(),
                    "employee_code": employee_code.strip(),
                    "email": email.strip(),
                    "phone": phone.strip() or None,
                    "department": department,
                    "company": company,
                    "pfnumber": pfnumber.strip(),
                    "ESINumber": esi_number.strip(),
                    "accountnumber": accountnumber.strip(),
                    "IFSCCode": ifsc_code.strip(),
                    "status": status,
                }

                try:
                    api_post("/employees/", payload)
                    st.success("Employee created successfully!")
                    st.rerun()

                except requests.HTTPError as error:
                    st.error(
                        f"API error: {error.response.text}"
                    )

                except requests.RequestException as error:
                    st.error(f"Connection error: {error}")


# ----------------------------------
# UPDATE EMPLOYEE
# ----------------------------------

elif page == "Update Employee":

    page_header(
        "Update Employee",
        "Select an employee and update their information.",
    )

    employees = get_employee_data()

    if employees is not None and employees:

        employee_options = {
            f"{emp['id']} - {emp['full_name']}": emp
            for emp in employees
        }

        selected = st.selectbox(
            "Select Employee",
            list(employee_options.keys()),
        )

        employee = employee_options[selected]

        with st.form("update_employee_form"):

            col1, col2 = st.columns(2)

            with col1:
                full_name = st.text_input(
                    "Full Name",
                    value=employee.get("full_name") or "",
                )
                employee_code = st.text_input(
                    "Employee_code",
                    value = employee.get("employee_code") or "",

                )

                email = st.text_input(
                    "Email",
                    value=employee.get("email") or "",
                )

                phone = st.text_input(
                    "Phone",
                    value=employee.get("phone") or "",
                )

                department = st.text_input(
                    "Department",
                    value=employee.get("department") or "",
                )


            with col2:
                company = st.text_input(
                    "Compnay",
                    value=employee.get("company") or "",
                )

                pfnumber = st.text_input(
                    "PF Number",
                    value=employee.get("pfnumber") or "",
                )

                esi_number = st.text_input(
                    "ESI Number",
                    value=employee.get("ESINumber") or "",
                )

                status = st.selectbox(
                    "Status",
                    ["Active", "Inactive"],
                    index=(
                        0 if employee.get("status") == "Active"
                        else 1
                    ),
                )

            accountnumber = st.text_input(
                "Bank Account Number",
                value=employee.get("accountnumber") or "",
            )

            ifsc_code = st.text_input(
                "IFSC Code",
                value=employee.get("IFSCCode") or "",
            )

            submitted = st.form_submit_button(
                "💾 Save Changes",
                use_container_width=True,
                type="primary",
            )

            if submitted:

                payload = {
                    "full_name": full_name.strip(),
                    "employee_code": employee_code.strip(),
                    "email": email.strip(),
                    "phone": phone.strip() or None,
                    "department": department.strip(),
                    "company":company.strip(),
                    "pfnumber": pfnumber.strip(),
                    "ESINumber": esi_number.strip(),
                    "accountnumber": accountnumber.strip(),
                    "IFSCCode": ifsc_code.strip(),
                    "status": status,
                }

                try:
                    api_put(
                        f"/employees/{employee['id']}",
                        payload,
                    )

                    st.success("Employee updated successfully!")
                    st.rerun()

                except requests.HTTPError as error:
                    st.error(
                        f"API error: {error.response.text}"
                    )

                except requests.RequestException as error:
                    st.error(f"Connection error: {error}")

    elif employees == []:
        st.info("No employees available to update.")


# ----------------------------------
# DELETE EMPLOYEE
# ----------------------------------

elif page == "Delete Employee":

    page_header(
        "Delete Employee",
        "Remove an employee record from the database.",
    )

    employees = get_employee_data()

    if employees is not None and employees:

        employee_options = {
            f"{emp['id']} - {emp['full_name']}": emp
            for emp in employees
        }

        selected = st.selectbox(
            "Select Employee",
            list(employee_options.keys()),
        )

        employee = employee_options[selected]

        st.warning(
            f"You are about to delete employee: "
            f"{employee['full_name']} "
            f"({employee['email']})."
        )

        confirm = st.checkbox(
            "I confirm that I want to delete this employee."
        )

        if st.button(
            "🗑 Delete Employee",
            type="primary",
            use_container_width=True,
            disabled=not confirm,
        ):

            try:
                api_delete(
                    f"/employees/{employee['id']}"
                )

                st.success("Employee deleted successfully!")
                st.rerun()

            except requests.HTTPError as error:
                st.error(
                    f"API error: {error.response.text}"
                )

            except requests.RequestException as error:
                st.error(f"Connection error: {error}")

    elif employees == []:
        st.info("No employees available to delete.")
