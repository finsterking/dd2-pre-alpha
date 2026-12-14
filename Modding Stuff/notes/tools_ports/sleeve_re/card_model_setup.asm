; sub_14033ebc0  0x14033ebc0-0x14033ee8c  (716 bytes)
  14033ebc0  mov qword ptr [rsp + 0x10], rbx
  14033ebc5  mov qword ptr [rsp + 0x20], rbp
  14033ebca  push rsi
  14033ebcb  push rdi
  14033ebcc  push r14
  14033ebce  sub rsp, 0x30
  14033ebd2  mov rdi, rdx
  14033ebd5  mov rbx, rcx
  14033ebd8  mov rcx, qword ptr [rcx + 0x158]
  14033ebdf  test rcx, rcx
  14033ebe2  je loc_14033ebf1
  14033ebe4  call 0x1404ea640                                     ; sub_1404ea640
  14033ebe9  mov rcx, rax
  14033ebec  test rax, rax
  14033ebef  jne loc_14033ec26
loc_14033ebf1:
  14033ebf1  lea rcx, [rbx + 0x160]
  14033ebf8  cmp qword ptr [rcx], 0
  14033ebfc  je loc_14033ec86
  14033ec02  cmp qword ptr [rcx + 8], 0
  14033ec07  je loc_14033ec86
  14033ec09  mov dl, 1
  14033ec0b  call 0x1404ea650                                     ; sub_1404ea650
  14033ec10  mov rcx, rax
  14033ec13  test rax, rax
  14033ec16  je loc_14033ec86
  14033ec18  mov rax, qword ptr [rax + 0xa8]
  14033ec1f  mov qword ptr [rbx + 0x158], rax
loc_14033ec26:
  14033ec26  cmp byte ptr [rcx + 0xcb], 0
  14033ec2d  jne loc_14033ec86
  14033ec2f  mov rcx, qword ptr [rbx + 0x170]
  14033ec36  test rcx, rcx
  14033ec39  je loc_14033ec48
  14033ec3b  call 0x1404ea640                                     ; sub_1404ea640
  14033ec40  mov rcx, rax
  14033ec43  test rax, rax
  14033ec46  jne loc_14033ec79
loc_14033ec48:
  14033ec48  lea rcx, [rbx + 0x178]
  14033ec4f  cmp qword ptr [rcx], 0
  14033ec53  je loc_14033ec86
  14033ec55  cmp qword ptr [rcx + 8], 0
  14033ec5a  je loc_14033ec86
  14033ec5c  mov dl, 1
  14033ec5e  call 0x1404ea650                                     ; sub_1404ea650
  14033ec63  mov rcx, rax
  14033ec66  test rax, rax
  14033ec69  je loc_14033ec86
  14033ec6b  mov rax, qword ptr [rax + 0xa8]
  14033ec72  mov qword ptr [rbx + 0x170], rax
loc_14033ec79:
  14033ec79  cmp byte ptr [rcx + 0xcb], 0
  14033ec80  je loc_14033ee79
loc_14033ec86:
  14033ec86  mov rbp, qword ptr [rbx + 0xe8]
  14033ec8d  call 0x1403a41f0                                     ; game_alloc
  14033ec92  mov r14, rax
  14033ec95  mov rcx, qword ptr [rax]
  14033ec98  mov r9, qword ptr [rcx + 8]
  14033ec9c  lea r8, [rsp + 0x50]
  14033eca1  mov edx, 0x260
  14033eca6  mov rcx, rax
  14033eca9  call r9
  14033ecac  test rax, rax
  14033ecaf  je loc_14033ed20
  14033ecb1  mov rcx, rax
  14033ecb4  call 0x140280d30                                     ; sub_140280d30
  14033ecb9  mov rsi, rax
  14033ecbc  mov r9, r14
  14033ecbf  lea r8, [rsp + 0x50]
  14033ecc4  mov rdx, rax
  14033ecc7  mov rcx, rbp
  14033ecca  call 0x1404eee80                                     ; task_add
  14033eccf  mov rdx, rsi
  14033ecd2  mov rcx, rbp
  14033ecd5  call 0x1404ef0f0                                     ; task_start
  14033ecda  test rsi, rsi
  14033ecdd  je loc_14033ed3e
  14033ecdf  mov rax, qword ptr [rsi + 0xa8]
  14033ece6  mov qword ptr [rbx + 0x170], rax
  14033eced  movups xmm0, xmmword ptr [rsi + 0xb0]
  14033ecf4  movups xmmword ptr [rbx + 0x178], xmm0
  14033ecfb  mov rcx, qword ptr [rsi + 0xe8]
  14033ed02  mov rax, qword ptr [rcx + 0xa8]
  14033ed09  mov qword ptr [rbx + 0x158], rax
  14033ed10  movups xmm0, xmmword ptr [rcx + 0xb0]
  14033ed17  movups xmmword ptr [rbx + 0x160], xmm0
  14033ed1e  jmp loc_14033ed3e
loc_14033ed20:
  14033ed20  xor esi, esi
  14033ed22  mov r9, r14
  14033ed25  lea r8, [rsp + 0x50]
  14033ed2a  xor edx, edx
  14033ed2c  mov rcx, rbp
  14033ed2f  call 0x1404eee80                                     ; task_add
  14033ed34  xor edx, edx
  14033ed36  mov rcx, rbp
  14033ed39  call 0x1404ef0f0                                     ; task_start
loc_14033ed3e:
  14033ed3e  mov rcx, rdi
  14033ed41  call 0x140116540                                     ; card_id_ref
  14033ed46  mov rcx, rax
  14033ed49  call 0x1402768c0                                     ; sub_1402768c0
  14033ed4e  test eax, eax
  14033ed50  je loc_14033ee79
  14033ed56  mov rcx, rdi
  14033ed59  call 0x140116540                                     ; card_id_ref
  14033ed5e  mov rcx, rax
  14033ed61  call 0x1402768c0                                     ; sub_1402768c0
  14033ed66  cmp eax, 0x1869f
  14033ed6b  je loc_14033ee79
  14033ed71  mov rbp, qword ptr [rip + 0x8be678]                  ; 0x140bfd3f0 g_game
  14033ed78  mov rcx, rdi
  14033ed7b  call 0x140117590                                     ; card_owner
  14033ed80  cmp ax, 1
  14033ed84  ja loc_14033ed9f
  14033ed86  movsx rax, ax
  14033ed8a  add rax, 0x1c
  14033ed8e  imul rcx, rax, 0x38
  14033ed92  add rcx, rbp
  14033ed95  call 0x1400549b0                                     ; fighter_of
  14033ed9a  mov rbp, rax
  14033ed9d  jmp loc_14033eda1
loc_14033ed9f:
  14033ed9f  xor ebp, ebp
loc_14033eda1:
  14033eda1  mov rcx, rdi
  14033eda4  call 0x140116540                                     ; card_id_ref
  14033eda9  mov ecx, dword ptr [rax]
  14033edab  mov dword ptr [rsp + 0x60], ecx
  14033edaf  lea rcx, [rsp + 0x60]
  14033edb4  call 0x140277990                                     ; sub_140277990
  14033edb9  mov byte ptr [rbx + 0x14a], al
  14033edbf  lea rcx, [rsp + 0x60]
  14033edc4  call 0x140003200                                     ; sub_140003200 [DataTransferBase::vf1 (+714 classes)]
  14033edc9  mov rcx, rdi
  14033edcc  call 0x140116540                                     ; card_id_ref
  14033edd1  mov rcx, rax
  14033edd4  call 0x1402768c0                                     ; sub_1402768c0
  14033edd9  mov dword ptr [rsp + 0x20], eax
  14033eddd  mov rcx, rdi
  14033ede0  call 0x1401174a0                                     ; sub_1401174a0
  14033ede5  cmp ax, 0x10
  14033ede9  je loc_14033ee1f
  14033edeb  mov rcx, rdi
  14033edee  call 0x1401174a0                                     ; sub_1401174a0
  14033edf3  cmp ax, 0x12
  14033edf7  je loc_14033ee1f
  14033edf9  mov rcx, rdi
  14033edfc  call 0x1401174a0                                     ; sub_1401174a0
  14033ee01  cmp ax, 0x15
  14033ee05  jne loc_14033ee11
  14033ee07  mov dword ptr [rsp + 0x28], 0x114
  14033ee0f  jmp loc_14033ee2f
loc_14033ee11:
  14033ee11  lea rcx, [rbp + 0x118]
  14033ee18  call 0x1402cec20                                     ; sub_1402cec20
  14033ee1d  jmp loc_14033ee2b
loc_14033ee1f:
  14033ee1f  lea rcx, [rbp + 0x118]
  14033ee26  call 0x140190530                                     ; sub_140190530
loc_14033ee2b:
  14033ee2b  mov dword ptr [rsp + 0x28], eax
loc_14033ee2f:
  14033ee2f  mov dword ptr [rsp + 0x24], 0
  14033ee37  mov rcx, rdi
  14033ee3a  call 0x140116540                                     ; card_id_ref
  14033ee3f  mov rcx, rax
  14033ee42  call 0x140277990                                     ; sub_140277990
  14033ee47  test al, al
  14033ee49  je loc_14033ee62
  14033ee4b  mov rcx, rdi
  14033ee4e  call 0x140116540                                     ; card_id_ref
  14033ee53  mov rcx, rax
  14033ee56  call 0x140276de0                                     ; kira_group
  14033ee5b  movsx edx, ax
  14033ee5e  mov dword ptr [rsp + 0x24], edx
loc_14033ee62:
  14033ee62  mov eax, dword ptr [rsp + 0x28]
  14033ee66  mov dword ptr [rbx + 0x14c], eax
  14033ee6c  lea rdx, [rsp + 0x20]
  14033ee71  mov rcx, rsi
  14033ee74  call 0x1402813c0                                     ; sub_1402813c0
loc_14033ee79:
  14033ee79  mov rbx, qword ptr [rsp + 0x58]
  14033ee7e  mov rbp, qword ptr [rsp + 0x68]
  14033ee83  add rsp, 0x30
  14033ee87  pop r14
  14033ee89  pop rdi
  14033ee8a  pop rsi
  14033ee8b  ret
