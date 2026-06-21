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
import type { Asset, Employee } from '@/types'

const columns = [
  { key: 'asset_code', label: 'Code', sortable: true, width: '110px' },
  { key: 'asset_name', label: 'Asset' },
  { key: 'asset_type', label: 'Type' },
  { key: 'serial_number', label: 'Serial' },
  { key: 'assigned_to_name', label: 'Assigned To' },
  { key: 'status', label: 'Status', render: (v: unknown) => <StatusBadge status={v as string} /> },
  { key: 'purchase_date', label: 'Purchased' },
]

const defaultForm = {
  asset_code: '',
  asset_name: '',
  asset_type: '',
  serial_number: '',
  assigned_to: '',
  status: 'AVAILABLE',
  purchase_date: '',
  is_active: true,
}

type AssetForm = typeof defaultForm

export default function AssetManagementPage() {
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [isModalOpen, setModalOpen] = useState(false)
  const [editingAsset, setEditingAsset] = useState<Asset | null>(null)
  const queryClient = useQueryClient()
  const { register, handleSubmit, reset } = useForm<AssetForm>({ defaultValues: defaultForm })

  const { data, isLoading, refetch } = useQuery({
    queryKey: ['hr-assets', page, search],
    queryFn: async () => {
      const res = await apiClient.get('/api/hr/assets', { params: { page, limit: 20, search: search || undefined } })
      return res.data
    },
  })

  const { data: employeeOptions } = useQuery({
    queryKey: ['hr-employees-select'],
    queryFn: async () => {
      const res = await apiClient.get('/api/hr/employees', { params: { page: 1, limit: 200 } })
      return res.data.data
    },
    staleTime: 1000 * 60 * 5,
  })

  const saveMutation = useMutation({
    mutationFn: async (payload: AssetForm) => {
      const body = {
        ...payload,
        assigned_to: payload.assigned_to ? Number(payload.assigned_to) : null,
      }
      return editingAsset
        ? apiClient.put(`/api/hr/assets/${editingAsset.asset_id}`, body)
        : apiClient.post('/api/hr/assets', body)
    },
    onSuccess: () => {
      toast.success(editingAsset ? 'Asset updated!' : 'Asset created!')
      queryClient.invalidateQueries({ queryKey: ['hr-assets'] })
      setModalOpen(false)
      reset(defaultForm)
      setEditingAsset(null)
    },
    onError: (err: unknown) => {
      const e = err as { response?: { data?: { detail?: string } } }
      toast.error(e.response?.data?.detail || 'Operation failed')
    },
  })

  const deleteMutation = useMutation({
    mutationFn: (id: number) => apiClient.delete(`/api/hr/assets/${id}`),
    onSuccess: () => {
      toast.success('Asset deactivated')
      queryClient.invalidateQueries({ queryKey: ['hr-assets'] })
    },
  })

  const openNew = () => { reset(defaultForm); setEditingAsset(null); setModalOpen(true) }
  const openEdit = (item: Asset) => {
    setEditingAsset(item)
    reset({
      asset_code: item.asset_code,
      asset_name: item.asset_name,
      asset_type: item.asset_type || '',
      serial_number: item.serial_number || '',
      assigned_to: item.assigned_to ? String(item.assigned_to) : '',
      status: item.status || 'AVAILABLE',
      purchase_date: item.purchase_date || '',
      is_active: item.is_active,
    })
    setModalOpen(true)
  }

  return (
    <div className="flex flex-col h-full">
      <PageHeader title="Asset Management" subtitle="Manage employee assets and assignments" onNew={openNew} newLabel="New Asset" />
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
          getRowKey={(row) => (row as Asset).asset_id}
          rowActions={(row) => {
            const asset = row as Asset
            return (
              <>
                <button onClick={() => openEdit(asset)} className="text-blue-500 hover:text-blue-700 p-1">
                  <Edit2 size={15} />
                </button>
                <button onClick={() => { if (confirm('Deactivate this asset?')) deleteMutation.mutate(asset.asset_id) }} className="text-red-400 hover:text-red-600 p-1">
                  <Trash2 size={15} />
                </button>
              </>
            )
          }}
        />
      </div>

      <Modal
        isOpen={isModalOpen}
        onClose={() => { setModalOpen(false); setEditingAsset(null) }}
        title={editingAsset ? 'Edit Asset' : 'New Asset'}
        size="lg"
        footer={
          <>
            <button className="btn-secondary" onClick={() => { setModalOpen(false); setEditingAsset(null) }}>Cancel</button>
            <button className="btn-primary" onClick={handleSubmit((data) => saveMutation.mutate(data))}>
              {saveMutation.isLoading ? 'Saving...' : 'Save'}
            </button>
          </>
        }
      >
        <form className="grid grid-cols-2 gap-4">
          <div>
            <label className="label">Asset Code</label>
            <input className="input" {...register('asset_code')} placeholder="AST-001" />
          </div>
          <div>
            <label className="label">Asset Name</label>
            <input className="input" {...register('asset_name')} placeholder="Laptop" />
          </div>
          <div>
            <label className="label">Asset Type</label>
            <input className="input" {...register('asset_type')} placeholder="Hardware" />
          </div>
          <div>
            <label className="label">Serial Number</label>
            <input className="input" {...register('serial_number')} />
          </div>
          <div>
            <label className="label">Assigned To</label>
            <select className="input" {...register('assigned_to')}>
              <option value="">None</option>
              {employeeOptions?.map((emp: Employee) => (
                <option key={emp.employee_id} value={emp.employee_id}>{`${emp.first_name} ${emp.last_name}`}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="label">Purchase Date</label>
            <input className="input" type="date" {...register('purchase_date')} />
          </div>
          <div>
            <label className="label">Status</label>
            <select className="input" {...register('status')}>
              <option value="AVAILABLE">AVAILABLE</option>
              <option value="ASSIGNED">ASSIGNED</option>
              <option value="MAINTENANCE">MAINTENANCE</option>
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
