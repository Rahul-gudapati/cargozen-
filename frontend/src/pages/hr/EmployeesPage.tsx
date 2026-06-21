import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Edit2, Trash2 } from 'lucide-react'
import toast from 'react-hot-toast'
import apiClient from '@/api/client'
import DataTable from '@/components/common/DataTable/DataTable'
import PageHeader from '@/components/common/PageHeader'
import Modal from '@/components/common/Modal'
import StatusBadge from '@/components/common/StatusBadge'
import { useForm } from 'react-hook-form'
import type { Employee } from '@/types'

const columns = [
  { key: 'employee_code', label: 'Code', sortable: true, width: '110px' },
  { key: 'first_name', label: 'First Name', sortable: true },
  { key: 'last_name', label: 'Last Name', sortable: true },
  { key: 'email', label: 'Email' },
  { key: 'department', label: 'Department' },
  { key: 'role', label: 'Role' },
  { key: 'manager_name', label: 'Manager' },
  { key: 'status', label: 'Status', render: (v: unknown) => <StatusBadge status={v as string} /> },
]

const defaultForm = {
  employee_code: '',
  first_name: '',
  last_name: '',
  email: '',
  phone: '',
  department: '',
  role: '',
  manager_id: '',
  date_of_joining: '',
  status: 'ACTIVE',
  is_active: true,
}

type EmployeeForm = typeof defaultForm

export default function EmployeesPage() {
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [isModalOpen, setModalOpen] = useState(false)
  const [editingEmployee, setEditingEmployee] = useState<Employee | null>(null)
  const queryClient = useQueryClient()
  const { register, handleSubmit, reset, setValue } = useForm<EmployeeForm>({ defaultValues: defaultForm })

  const { data, isLoading, refetch } = useQuery({
    queryKey: ['hr-employees', page, search],
    queryFn: async () => {
      const res = await apiClient.get('/api/hr/employees', { params: { page, limit: 20, search: search || undefined } })
      return res.data
    },
  })

  const { data: managersData } = useQuery({
    queryKey: ['hr-managers'],
    queryFn: async () => {
      const res = await apiClient.get('/api/hr/employees', { params: { page: 1, limit: 200 } })
      return res.data.data
    },
    staleTime: 1000 * 60 * 5,
  })

  const saveMutation = useMutation({
    mutationFn: async (payload: EmployeeForm) => {
      const body = {
        ...payload,
        manager_id: payload.manager_id ? Number(payload.manager_id) : None,
      }
      return editingEmployee
        ? apiClient.put(`/api/hr/employees/${editingEmployee.employee_id}`, body)
        : apiClient.post('/api/hr/employees', body)
    },
    onSuccess: () => {
      toast.success(editingEmployee ? 'Employee updated!' : 'Employee created!')
      queryClient.invalidateQueries({ queryKey: ['hr-employees'] })
      setModalOpen(false)
      reset(defaultForm)
      setEditingEmployee(null)
    },
    onError: (err: unknown) => {
      const e = err as { response?: { data?: { detail?: string } } }
      toast.error(e.response?.data?.detail || 'Operation failed')
    },
  })

  const deleteMutation = useMutation({
    mutationFn: (id: number) => apiClient.delete(`/api/hr/employees/${id}`),
    onSuccess: () => {
      toast.success('Employee deactivated')
      queryClient.invalidateQueries({ queryKey: ['hr-employees'] })
    },
  })

  const openNew = () => {
    reset(defaultForm)
    setEditingEmployee(null)
    setModalOpen(true)
  }

  const openEdit = (item: Employee) => {
    setEditingEmployee(item)
    reset({
      employee_code: item.employee_code,
      first_name: item.first_name,
      last_name: item.last_name,
      email: item.email || '',
      phone: item.phone || '',
      department: item.department || '',
      role: item.role || '',
      manager_id: item.manager_id ? String(item.manager_id) : '',
      date_of_joining: item.date_of_joining || '',
      status: item.status || 'ACTIVE',
      is_active: item.is_active,
    })
    setModalOpen(true)
  }

  return (
    <div className="flex flex-col h-full">
      <PageHeader title="Employees" subtitle="Manage employee records" onNew={openNew} newLabel="New Employee" />
      <div className="flex-1 p-6 overflow-hidden">
        <DataTable
          columns={columns}
          data={data?.data || []}
          total={data?.total || 0}
          page={page}
          limit={20}
          onPageChange={setPage}
          onSearch={setSearch}
          onRefresh={() => refetch()}
          isLoading={isLoading}
          getRowKey={(row) => (row as Employee).employee_id}
          rowActions={(row) => {
            const employee = row as Employee
            return (
              <>
                <button onClick={() => openEdit(employee)} className="text-blue-500 hover:text-blue-700 p-1">
                  <Edit2 size={15} />
                </button>
                <button onClick={() => {
                  if (confirm('Deactivate this employee?')) deleteMutation.mutate(employee.employee_id)
                }} className="text-red-400 hover:text-red-600 p-1">
                  <Trash2 size={15} />
                </button>
              </>
            )
          }}
        />
      </div>

      <Modal
        isOpen={isModalOpen}
        onClose={() => { setModalOpen(false); setEditingEmployee(null) }}
        title={editingEmployee ? 'Edit Employee' : 'New Employee'}
        size="xl"
        footer={
          <>
            <button className="btn-secondary" onClick={() => { setModalOpen(false); setEditingEmployee(null) }}>Cancel</button>
            <button className="btn-primary" onClick={handleSubmit((data) => saveMutation.mutate(data))}>
              {saveMutation.isLoading ? 'Saving...' : 'Save'}
            </button>
          </>
        }
      >
        <form className="grid grid-cols-2 gap-4">
          <div>
            <label className="label">Employee Code</label>
            <input className="input" {...register('employee_code')} placeholder="EMP001" />
          </div>
          <div>
            <label className="label">Email</label>
            <input className="input" type="email" {...register('email')} placeholder="email@example.com" />
          </div>
          <div>
            <label className="label">First Name</label>
            <input className="input" {...register('first_name')} />
          </div>
          <div>
            <label className="label">Last Name</label>
            <input className="input" {...register('last_name')} />
          </div>
          <div>
            <label className="label">Phone</label>
            <input className="input" {...register('phone')} />
          </div>
          <div>
            <label className="label">Department</label>
            <input className="input" {...register('department')} />
          </div>
          <div>
            <label className="label">Role</label>
            <input className="input" {...register('role')} />
          </div>
          <div>
            <label className="label">Date of Joining</label>
            <input className="input" type="date" {...register('date_of_joining')} />
          </div>
          <div>
            <label className="label">Manager</label>
            <select className="input" {...register('manager_id')}>
              <option value="">None</option>
              {managersData?.map((mgr: Employee) => (
                <option key={mgr.employee_id} value={mgr.employee_id}>{`${mgr.first_name} ${mgr.last_name}`}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="label">Status</label>
            <select className="input" {...register('status')}>
              <option value="ACTIVE">ACTIVE</option>
              <option value="INACTIVE">INACTIVE</option>
              <option value="PENDING">PENDING</option>
            </select>
          </div>
          <div className="col-span-2">
            <label className="flex items-center gap-2 cursor-pointer">
              <input type="checkbox" {...register('is_active')} className="rounded text-blue-600" />
              <span className="text-sm text-gray-700">Active</span>
            </label>
          </div>
        </form>
      </Modal>
    </div>
  )
}
