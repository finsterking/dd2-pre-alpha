; sub_140484b30  0x140484b30-0x140484e6a  (826 bytes)
  140484b30  mov qword ptr [rsp + 8], rbx
  140484b35  mov qword ptr [rsp + 0x10], rsi
  140484b3a  mov qword ptr [rsp + 0x18], rdi
  140484b3f  mov qword ptr [rsp + 0x20], r14
  140484b44  push rbp
  140484b45  mov rbp, rsp
  140484b48  sub rsp, 0x70
  140484b4c  mov rdi, r8
  140484b4f  mov r14, rdx
  140484b52  mov rbx, rcx
  140484b55  lea rsi, [rcx + 0x118]
  140484b5c  mov ecx, dword ptr [rsi]
  140484b5e  call 0x14027a280                                     ; sub_14027a280
  140484b63  imul eax, dword ptr [rbx + 0x11c]
  140484b6a  mov dword ptr [rbx + 0x138], eax
  140484b70  mov r9d, dword ptr [rbx + 0x14c]
  140484b77  mov qword ptr [rsp + 0x30], rdi
  140484b7c  mov r8, rsi
  140484b7f  lea rdx, [rbp - 0x30]
  140484b83  mov rcx, rbx
  140484b86  mov qword ptr [rsp + 0x28], r14
  140484b8b  xor edi, edi
  140484b8d  mov dword ptr [rsp + 0x20], edi
  140484b91  cmp dword ptr [rbx + 0x140], edi
  140484b97  jne loc_140484d11
  140484b9d  call 0x140484240                                     ; sub_140484240
  140484ba2  mov rdx, qword ptr [rbp - 0x30]
  140484ba6  mov qword ptr [rbx + 0x150], rdx
  140484bad  mov rax, qword ptr [rbp - 0x20]
  140484bb1  mov qword ptr [rbx + 0x180], rax
  140484bb8  mov eax, dword ptr [rbp - 0x18]
  140484bbb  mov dword ptr [rbx + 0x188], eax
  140484bc1  cmp byte ptr [rbp - 0x28], dil
  140484bc5  je loc_140484be0
  140484bc7  mov r9d, dword ptr [rbx + 0x140]
  140484bce  mov r8, rsi
  140484bd1  mov rcx, rbx
  140484bd4  call 0x140484090                                     ; sub_140484090
  140484bd9  mov qword ptr [rbx + 0x160], rax
loc_140484be0:
  140484be0  test dword ptr [rbx + 0x14c], 0x100
  140484bea  je loc_140484d05
  140484bf0  mov rax, qword ptr [rip + 0xcea1891]                 ; 0x14d326488 g_lgx_system
  140484bf7  mov rcx, qword ptr [rax + 0x6c0]
  140484bfe  mov rax, qword ptr [rcx]
  140484c01  call qword ptr [rax + 0x18]
  140484c04  nop
  140484c05  mov rax, qword ptr [rip + 0xcea187c]                 ; 0x14d326488 g_lgx_system
  140484c0c  mov r14, qword ptr [rax + 0x6b8]
  140484c13  xorps xmm0, xmm0
  140484c16  movdqu xmmword ptr [rbp - 0x2c], xmm0
  140484c1b  mov dl, 1
  140484c1d  mov ecx, dword ptr [rsi]
  140484c1f  call 0x1404654e0                                     ; sub_1404654e0
  140484c24  mov dword ptr [rbp - 0x30], eax
  140484c27  cmp eax, 0x64
  140484c2a  je loc_140484c31
  140484c2c  cmp eax, 0x6b
  140484c2f  jne loc_140484c38
loc_140484c31:
  140484c31  mov dword ptr [rbp - 0x30], 0x1c
loc_140484c38:
  140484c38  mov ecx, dword ptr [rbx + 0x12c]
  140484c3e  test ecx, ecx
  140484c40  je loc_140484c82
  140484c42  sub ecx, 1
  140484c45  je loc_140484c7b
  140484c47  sub ecx, 2
  140484c4a  je loc_140484c69
  140484c4c  sub ecx, 1
  140484c4f  je loc_140484c62
  140484c51  cmp ecx, 1
  140484c54  jne loc_140484c5d
  140484c56  mov ecx, 5
  140484c5b  jmp loc_140484c92
loc_140484c5d:
  140484c5d  mov ecx, dword ptr [rbp - 0x2c]
  140484c60  jmp loc_140484c95
loc_140484c62:
  140484c62  mov ecx, 3
  140484c67  jmp loc_140484c92
loc_140484c69:
  140484c69  mov ecx, edi
  140484c6b  cmp word ptr [rbx + 0x130], 1
  140484c73  seta cl
  140484c76  add ecx, 2
  140484c79  jmp loc_140484c92
loc_140484c7b:
  140484c7b  mov ecx, 8
  140484c80  jmp loc_140484c92
loc_140484c82:
  140484c82  mov ecx, edi
  140484c84  cmp word ptr [rbx + 0x130], 1
  140484c8c  seta cl
  140484c8f  add ecx, 4
loc_140484c92:
  140484c92  mov dword ptr [rbp - 0x2c], ecx
loc_140484c95:
  140484c95  movzx edx, word ptr [rbx + 0x130]
  140484c9c  sub ecx, 2
  140484c9f  je loc_140484cc3
  140484ca1  sub ecx, 1
  140484ca4  je loc_140484cc0
  140484ca6  sub ecx, 1
  140484ca9  je loc_140484cc3
  140484cab  sub ecx, 1
  140484cae  je loc_140484cc0
  140484cb0  cmp ecx, 3
  140484cb3  jne loc_140484cc6
  140484cb5  mov eax, dword ptr [rbx + 0x124]
  140484cbb  mov dword ptr [rbp - 0x20], eax
  140484cbe  jmp loc_140484cc3
loc_140484cc0:
  140484cc0  mov dword ptr [rbp - 0x20], edx
loc_140484cc3:
  140484cc3  mov dword ptr [rbp - 0x28], edi
loc_140484cc6:
  140484cc6  mov rax, qword ptr [r14]
  140484cc9  lea r9, [rbx + 0x178]
  140484cd0  lea r8, [rbp - 0x30]
  140484cd4  mov rdx, qword ptr [rbx + 0x150]
  140484cdb  mov rcx, r14
  140484cde  call qword ptr [rax + 0x40]
  140484ce1  mov edx, eax
  140484ce3  mov rcx, qword ptr [rip + 0xcea179e]                 ; 0x14d326488 g_lgx_system
  140484cea  call 0x140463fa0                                     ; sub_140463fa0
  140484cef  nop
  140484cf0  mov rax, qword ptr [rip + 0xcea1791]                 ; 0x14d326488 g_lgx_system
  140484cf7  mov rcx, qword ptr [rax + 0x6c0]
  140484cfe  mov rax, qword ptr [rcx]
  140484d01  call qword ptr [rax + 0x20]
  140484d04  nop
loc_140484d05:
  140484d05  lea r14, [rbx + 0x118]
  140484d0c  jmp loc_140484da3
loc_140484d11:
  140484d11  btr r9d, 0xa
  140484d16  call 0x140484240                                     ; sub_140484240
  140484d1b  mov rdx, qword ptr [rbp - 0x30]
  140484d1f  mov qword ptr [rbx + 0x150], rdx
  140484d26  mov rax, qword ptr [rbp - 0x20]
  140484d2a  mov qword ptr [rbx + 0x180], rax
  140484d31  mov eax, dword ptr [rbp - 0x18]
  140484d34  mov dword ptr [rbx + 0x188], eax
  140484d3a  cmp byte ptr [rbp - 0x28], dil
  140484d3e  je loc_140484d5e
  140484d40  xor r9d, r9d
  140484d43  mov r8, rsi
  140484d46  mov rcx, rbx
  140484d49  call 0x140484090                                     ; sub_140484090
  140484d4e  mov qword ptr [rbx + 0x160], rax
  140484d55  lea r14, [rbx + 0x118]
  140484d5c  jmp loc_140484d61
loc_140484d5e:
  140484d5e  mov r14, rsi
loc_140484d61:
  140484d61  mov r9d, dword ptr [rbx + 0x14c]
  140484d68  and r9d, 0xffffffef
  140484d6c  mov qword ptr [rsp + 0x30], rdi
  140484d71  mov qword ptr [rsp + 0x28], rdi
  140484d76  mov eax, dword ptr [rbx + 0x140]
  140484d7c  mov dword ptr [rsp + 0x20], eax
  140484d80  mov r8, rsi
  140484d83  lea rdx, [rbp - 0x30]
  140484d87  mov rcx, rbx
  140484d8a  call 0x140484240                                     ; sub_140484240
  140484d8f  movups xmm1, xmmword ptr [rax]
  140484d92  movups xmm0, xmmword ptr [rax + 0x10]
  140484d96  movups xmmword ptr [rbp - 0x20], xmm0
  140484d9a  movq qword ptr [rbx + 0x158], xmm1
loc_140484da3:
  140484da3  test dword ptr [rsi], 0x1000000
  140484da9  je loc_140484e4e
  140484daf  cmp qword ptr [rbx + 0x170], 0
  140484db7  jne loc_140484e4e
  140484dbd  mov rcx, qword ptr [rbx + 0x160]
  140484dc4  mov rax, qword ptr [rcx]
  140484dc7  lea rdx, [rbp - 0x30]
  140484dcb  call qword ptr [rax + 0x40]
  140484dce  mov eax, dword ptr [r14]
  140484dd1  cmp eax, 0x98321ea
  140484dd6  je loc_140484de8
  140484dd8  cmp eax, 0x98381e1
  140484ddd  jne loc_140484def
  140484ddf  mov dword ptr [rbp - 0x30], 0x2f
  140484de6  jmp loc_140484def
loc_140484de8:
  140484de8  mov dword ptr [rbp - 0x30], 0x16
loc_140484def:
  140484def  mov rax, qword ptr [rip + 0xcea1692]                 ; 0x14d326488 g_lgx_system
  140484df6  mov rcx, qword ptr [rax + 0x6c0]
  140484dfd  mov rax, qword ptr [rcx]
  140484e00  call qword ptr [rax + 0x18]
  140484e03  nop
  140484e04  mov rax, qword ptr [rip + 0xcea167d]                 ; 0x14d326488 g_lgx_system
  140484e0b  mov rcx, qword ptr [rax + 0x6b8]
  140484e12  mov rax, qword ptr [rcx]
  140484e15  lea r9, [rbx + 0x170]
  140484e1c  lea r8, [rbp - 0x30]
  140484e20  mov rdx, qword ptr [rbx + 0x150]
  140484e27  call qword ptr [rax + 0x38]
  140484e2a  mov edx, eax
  140484e2c  mov rcx, qword ptr [rip + 0xcea1655]                 ; 0x14d326488 g_lgx_system
  140484e33  call 0x140463fa0                                     ; sub_140463fa0
  140484e38  nop
  140484e39  mov rax, qword ptr [rip + 0xcea1648]                 ; 0x14d326488 g_lgx_system
  140484e40  mov rcx, qword ptr [rax + 0x6c0]
  140484e47  mov rax, qword ptr [rcx]
  140484e4a  call qword ptr [rax + 0x20]
  140484e4d  nop
loc_140484e4e:
  140484e4e  mov al, 1
  140484e50  lea r11, [rsp + 0x70]
  140484e55  mov rbx, qword ptr [r11 + 0x10]
  140484e59  mov rsi, qword ptr [r11 + 0x18]
  140484e5d  mov rdi, qword ptr [r11 + 0x20]
  140484e61  mov r14, qword ptr [r11 + 0x28]
  140484e65  mov rsp, r11
  140484e68  pop rbp
  140484e69  ret
