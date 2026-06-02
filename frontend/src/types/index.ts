export interface Employee {
  id: number
  employee_no: string
  name: string
  id_card?: string
  department?: string
  hire_date?: string
  status: string
}

export interface SalaryItem {
  id: number
  code: string
  name: string
  category: string
  is_taxable: boolean | number
  is_insurance_base: boolean | number
  sort_order: number
  description?: string
}

export interface InsuranceConfig {
  id: number
  name: string
  code: string
  employee_rate: string
  employer_rate: string
  base_min?: string
  base_max?: string
  effective_date: string
  city: string
}

export interface TaxStep {
  label: string
  value: string
}

export interface TaxBreakdown {
  month: number
  steps: TaxStep[]
  applicable_rate: string
  quick_deduction: string
  current_month_tax: string
}

export interface InsuranceDetail {
  code: string
  name: string
  base: string
  employee_rate: string
  employee_amount: string
  employer_rate: string
  employer_amount: string
}

export interface PayslipDetail {
  income_items: { name: string; code: string; amount: string; taxable: boolean }[]
  insurance_items: InsuranceDetail[]
  insurance_total_employee: string
  insurance_total_employer: string
  special_deductions: { type: string; amount: string; description?: string }[]
  tax_breakdown: TaxBreakdown
  other_deductions: { name: string; code: string; amount: string }[]
}

export interface Payslip {
  id: number
  employee_id: number
  employee_name?: string
  employee_no?: string
  department?: string
  pay_month: string
  gross_income: string
  total_insurance_employee: string
  total_insurance_employer: string
  taxable_income: string
  tax: string
  other_deductions: string
  net_salary: string
  employer_cost: string
  detail?: PayslipDetail
}

export interface BonusResult {
  employee_id: number
  bonus_year: number
  bonus_amount: string
  separate_tax: string
  consolidated_tax: string
  chosen_method: string
  final_tax: string
  tax_saved: string
}

export interface CostSummary {
  month: string
  total_gross: string
  total_insurance_employee: string
  total_insurance_employer: string
  total_tax: string
  total_net_salary: string
  total_employer_cost: string
  employee_count: number
}

export interface DepartmentCost {
  department: string
  employee_count: number
  total_gross: string
  total_employer_cost: string
  avg_salary: string
}

export interface MonthlyTrend {
  month: string
  total_gross: string
  total_net: string
  total_employer_cost: string
}
