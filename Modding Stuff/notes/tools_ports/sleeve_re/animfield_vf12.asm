; sub_14034cb80  0x14034cb80-0x14034d325  (1957 bytes)
; vtable slot of: fight::FightAnimField[12]
  14034cb80  mov qword ptr [rsp + 8], rcx
  14034cb85  push rbx
  14034cb86  push rbp
  14034cb87  push rsi
  14034cb88  push rdi
  14034cb89  push r12
  14034cb8b  push r13
  14034cb8d  push r14
  14034cb8f  push r15
  14034cb91  sub rsp, 0x48
  14034cb95  mov r13, rcx
  14034cb98  lea r14, [rcx + 0x510]
  14034cb9f  mov ebp, 2
  14034cba4  xor r12d, r12d
  14034cba7  lea r15, [rip + 0x4e1dea]                            ; 0x14082e998 vtable EffectPool
  14034cbae  nop
loc_14034cbb0:
  14034cbb0  mov rbx, qword ptr [r13 + 0xe8]
  14034cbb7  call 0x1403a41f0                                     ; game_alloc
  14034cbbc  mov r8, rax
  14034cbbf  mov rdx, rbx
  14034cbc2  lea rcx, [rsp + 0x98]
  14034cbca  call 0x1404ed860                                     ; task_node_new
  14034cbcf  mov rdi, rax
  14034cbd2  lea rbx, [rax + 0x20]
  14034cbd6  cmp qword ptr [rax + 0x18], rbx
  14034cbda  je loc_14034cbf9
  14034cbdc  call 0x1403a41f0                                     ; game_alloc
  14034cbe1  mov rcx, qword ptr [rax]
  14034cbe4  mov r9, qword ptr [rcx + 0x30]
  14034cbe8  xor r8d, r8d
  14034cbeb  mov rdx, qword ptr [rdi + 0x18]
  14034cbef  mov rcx, rax
  14034cbf2  call r9
  14034cbf5  mov qword ptr [rdi + 0x18], rbx
loc_14034cbf9:
  14034cbf9  mov byte ptr [rbx], 0
  14034cbfc  lea rcx, [rip + 0x4e192d]                            ; 0x14082e530 "EffectPool"
  14034cc03  call 0x1403a3d30                                     ; sub_1403a3d30
  14034cc08  inc eax
  14034cc0a  movsxd rsi, eax
  14034cc0d  cmp rsi, 0x80
  14034cc14  jbe loc_14034cc36
  14034cc16  call 0x1403a41f0                                     ; game_alloc
  14034cc1b  mov rcx, qword ptr [rax]
  14034cc1e  mov r9, qword ptr [rcx + 8]
  14034cc22  lea r8, [rsp + 0xa0]
  14034cc2a  mov rdx, rsi
  14034cc2d  mov rcx, rax
  14034cc30  call r9
  14034cc33  mov rbx, rax
loc_14034cc36:
  14034cc36  mov qword ptr [rdi + 0x18], rbx
  14034cc3a  mov r8, rsi
  14034cc3d  lea rdx, [rip + 0x4e18ec]                            ; 0x14082e530 "EffectPool"
  14034cc44  mov rcx, rbx
  14034cc47  call 0x140602812                                     ; sub_140602800+0x12
  14034cc4c  mov rax, qword ptr [rdi + 0x18]
  14034cc50  lea rbx, [rip + 0x6a265b]                            ; 0x1409ef2b2
  14034cc57  test rax, rax
  14034cc5a  cmovne rbx, rax
  14034cc5e  mov rcx, rbx
  14034cc61  call 0x1403a3d30                                     ; sub_1403a3d30
  14034cc66  test eax, eax
  14034cc68  je loc_14034cc99
  14034cc6a  mov r8d, eax
  14034cc6d  lea r15, [rip - 0x34cc74]                            ; 0x140000000 __ImageBase (switch tables are relative to it)
loc_14034cc74:
  14034cc74  movzx edx, al
  14034cc77  movzx ecx, byte ptr [rbx]
  14034cc7a  xor rdx, rcx
  14034cc7d  shr eax, 8
  14034cc80  xor eax, dword ptr [r15 + rdx*4 + 0x82e580]
  14034cc88  lea rbx, [rbx + 1]
  14034cc8c  sub r8, 1
  14034cc90  jne loc_14034cc74
  14034cc92  lea r15, [rip + 0x4e1cff]                            ; 0x14082e998 vtable EffectPool
loc_14034cc99:
  14034cc99  mov dword ptr [rdi + 0xa0], eax
  14034cc9f  call 0x1403a41f0                                     ; game_alloc
  14034cca4  mov rsi, rax
  14034cca7  mov rcx, qword ptr [rax]
  14034ccaa  mov r9, qword ptr [rcx + 8]
  14034ccae  lea r8, [rsp + 0x98]
  14034ccb6  mov edx, 0x160
  14034ccbb  mov rcx, rax
  14034ccbe  call r9
  14034ccc1  mov rbx, rax
  14034ccc4  test rax, rax
  14034ccc7  je loc_14034cd92
  14034cccd  mov qword ptr [rsp + 0xa8], rax
  14034ccd5  xor edx, edx
  14034ccd7  mov r8d, 0x160
  14034ccdd  mov rcx, rax
  14034cce0  call 0x14060281e                                     ; sub_140602800+0x1e
  14034cce5  lea rax, [rbx + 0x20]
  14034cce9  mov qword ptr [rbx + 0x18], rax
  14034cced  mov byte ptr [rax], 0
  14034ccf0  mov dword ptr [rbx + 0xa0], r12d
  14034ccf7  mov qword ptr [rbx + 0xa8], r12
  14034ccfe  mov qword ptr [rbx + 0xb0], r12
  14034cd05  mov qword ptr [rbx + 0xb8], r12
  14034cd0c  mov byte ptr [rbx + 0xc0], 0
  14034cd13  mov dword ptr [rbx + 0xc4], r12d
  14034cd1a  mov qword ptr [rbx + 0xc8], 0
  14034cd25  xorps xmm0, xmm0
  14034cd28  xor eax, eax
  14034cd2a  movups xmmword ptr [rbx + 0xd0], xmm0
  14034cd31  mov qword ptr [rbx + 0xe0], rax
  14034cd38  mov qword ptr [rbx + 0xe8], r12
  14034cd3f  mov qword ptr [rbx + 0xf8], rax
  14034cd46  mov byte ptr [rbx + 0xf0], al
  14034cd4c  mov byte ptr [rbx + 0x100], al
  14034cd52  mov qword ptr [rbx], r15
  14034cd55  mov word ptr [rbx + 0x108], ax
  14034cd5c  call 0x1403a41f0                                     ; game_alloc
  14034cd61  mov qword ptr [rbx + 0x110], rax
  14034cd68  mov qword ptr [rbx + 0x11c], r12
  14034cd6f  mov qword ptr [rbx + 0x128], r12
  14034cd76  call 0x1403a41f0                                     ; game_alloc
  14034cd7b  mov qword ptr [rbx + 0x138], rax
  14034cd82  mov qword ptr [rbx + 0x144], r12
  14034cd89  mov qword ptr [rbx + 0x150], r12
  14034cd90  jmp loc_14034cd95
loc_14034cd92:
  14034cd92  mov rbx, r12
loc_14034cd95:
  14034cd95  mov r9, rsi
  14034cd98  lea r8, [rsp + 0x98]
  14034cda0  mov rdx, rbx
  14034cda3  mov rcx, rdi
  14034cda6  call 0x1404eee80                                     ; task_add
  14034cdab  mov rdx, rbx
  14034cdae  mov rcx, rdi
  14034cdb1  call 0x1404ef0f0                                     ; task_start
  14034cdb6  mov rax, qword ptr [rbx + 0xa8]
  14034cdbd  mov qword ptr [r14], rax
  14034cdc0  movups xmm0, xmmword ptr [rbx + 0xb0]
  14034cdc7  movups xmmword ptr [r14 + 8], xmm0
  14034cdcc  mov r8b, 1
  14034cdcf  mov edx, 8
  14034cdd4  mov rcx, rbx
  14034cdd7  call 0x140056200                                     ; sub_140056200
  14034cddc  add r14, 0x18
  14034cde0  sub rbp, 1
  14034cde4  jne loc_14034cbb0
  14034cdea  xor bl, bl
  14034cdec  mov byte ptr [rsp + 0x98], bl
  14034cdf3  mov esi, r12d
  14034cdf6  mov dword ptr [rsp + 0x20], r12d
  14034cdfb  nop dword ptr [rax + rax]
loc_14034ce00:
  14034ce00  cmp si, 1
  14034ce04  ja loc_14034ce23
  14034ce06  movsx rax, si
  14034ce0a  add rax, 0x1c
  14034ce0e  imul rcx, rax, 0x38
  14034ce12  add rcx, qword ptr [rip + 0x8b05d7]                  ; 0x140bfd3f0 g_game
  14034ce19  call 0x1400549b0                                     ; fighter_of
  14034ce1e  mov rdi, rax
  14034ce21  jmp loc_14034ce26
loc_14034ce23:
  14034ce23  mov rdi, r12
loc_14034ce26:
  14034ce26  mov qword ptr [rsp + 0x30], rdi
  14034ce2b  mov r8d, esi
  14034ce2e  mov qword ptr [rsp + 0x38], r8
  14034ce33  imul r15, r8, 0x1140
  14034ce3a  add r15, 0x8a0
  14034ce41  add r15, r13
  14034ce44  lea rax, [rip - 0x34ce4b]                            ; 0x140000000 __ImageBase (switch tables are relative to it)
  14034ce4b  mov r8, qword ptr [rax + r8*8 + 0x82e980]
  14034ce53  mov rdx, qword ptr [r13 + 0xe8]
  14034ce5a  lea rcx, [rsp + 0xa8]
  14034ce62  call 0x1400c23d0                                     ; task_parent
  14034ce67  mov rcx, qword ptr [rax + 0xa8]
  14034ce6e  mov qword ptr [r15], rcx
  14034ce71  movups xmm0, xmmword ptr [rax + 0xb0]
  14034ce78  movups xmmword ptr [r15 + 8], xmm0
  14034ce7d  mov edx, dword ptr [rdi + 0x2ec]
  14034ce83  mov dword ptr [rsp + 0x24], edx
  14034ce87  xor esi, esi
  14034ce89  lea r14, [rip + 0x4e1600]                            ; 0x14082e490
loc_14034ce90:
  14034ce90  movsxd rax, esi
  14034ce93  imul r13, rax, 0xd0
  14034ce9a  cmp dword ptr [r14], 0
  14034ce9e  je loc_14034cfd2
  14034cea4  cmp esi, 7
  14034cea7  jne loc_14034ceb1
  14034cea9  test bl, bl
  14034ceab  jne loc_14034cfd2
loc_14034ceb1:
  14034ceb1  cmp edx, 2
  14034ceb4  jne loc_14034cec1
  14034ceb6  cmp byte ptr [r14 + 5], 0
  14034cebb  je loc_14034cfd2
loc_14034cec1:
  14034cec1  mov rbx, qword ptr [rip + 0x8b0528]                  ; 0x140bfd3f0 g_game
  14034cec8  test rbx, rbx
  14034cecb  je loc_14034cf32
  14034cecd  mov rcx, qword ptr [rbx + 0x1e0]
  14034ced4  test rcx, rcx
  14034ced7  je loc_14034cee6
  14034ced9  call 0x1404ea640                                     ; sub_1404ea640
  14034cede  mov rdi, rax
  14034cee1  test rax, rax
  14034cee4  jne loc_14034cf17
loc_14034cee6:
  14034cee6  lea rcx, [rbx + 0x1e8]
  14034ceed  cmp qword ptr [rcx], 0
  14034cef1  je loc_14034cf32
  14034cef3  cmp qword ptr [rcx + 8], 0
  14034cef8  je loc_14034cf32
  14034cefa  mov dl, 1
  14034cefc  call 0x1404ea650                                     ; sub_1404ea650
  14034cf01  mov rdi, rax
  14034cf04  test rax, rax
  14034cf07  je loc_14034cf32
  14034cf09  mov rax, qword ptr [rax + 0xa8]
  14034cf10  mov qword ptr [rbx + 0x1e0], rax
loc_14034cf17:
  14034cf17  cmp byte ptr [rdi + 0xcb], 0
  14034cf1e  jne loc_14034cf32
  14034cf20  mov rax, qword ptr [rdi]
  14034cf23  mov edx, 0x741a063a
  14034cf28  mov rcx, rdi
  14034cf2b  call qword ptr [rax + 0x10]
  14034cf2e  test al, al
  14034cf30  jne loc_14034cf34
loc_14034cf32:
  14034cf32  xor edi, edi
loc_14034cf34:
  14034cf34  mov ebp, dword ptr [r14]
  14034cf37  mov rcx, qword ptr [r15]
  14034cf3a  test rcx, rcx
  14034cf3d  je loc_14034cf4c
  14034cf3f  call 0x1404ea640                                     ; sub_1404ea640
  14034cf44  mov rbx, rax
  14034cf47  test rax, rax
  14034cf4a  jne loc_14034cf77
loc_14034cf4c:
  14034cf4c  cmp qword ptr [r15 + 8], 0
  14034cf51  je loc_14034cf92
  14034cf53  cmp qword ptr [r15 + 0x10], 0
  14034cf58  je loc_14034cf92
  14034cf5a  mov dl, 1
  14034cf5c  lea rcx, [r15 + 8]
  14034cf60  call 0x1404ea650                                     ; sub_1404ea650
  14034cf65  mov rbx, rax
  14034cf68  test rax, rax
  14034cf6b  je loc_14034cf92
  14034cf6d  mov rax, qword ptr [rax + 0xa8]
  14034cf74  mov qword ptr [r15], rax
loc_14034cf77:
  14034cf77  cmp byte ptr [rbx + 0xcb], 0
  14034cf7e  jne loc_14034cf92
  14034cf80  mov rax, qword ptr [rbx]
  14034cf83  mov edx, 0xacffc0a6
  14034cf88  mov rcx, rbx
  14034cf8b  call qword ptr [rax + 0x10]
  14034cf8e  test al, al
  14034cf90  jne loc_14034cf94
loc_14034cf92:
  14034cf92  xor ebx, ebx
loc_14034cf94:
  14034cf94  lea r9, [r15 + 0x18]
  14034cf98  add r9, r13
  14034cf9b  mov r8d, ebp
  14034cf9e  mov rdx, rbx
  14034cfa1  mov rcx, rdi
  14034cfa4  call 0x140153b90                                     ; sub_140153b90
  14034cfa9  mov edx, dword ptr [rsp + 0x24]
  14034cfad  test al, al
  14034cfaf  je loc_14034cfca
  14034cfb1  cmp esi, 7
  14034cfb4  jne loc_14034cfca
  14034cfb6  mov bl, 1
  14034cfb8  mov byte ptr [rsp + 0x98], bl
  14034cfbf  inc esi
  14034cfc1  add r14, 8
  14034cfc5  jmp loc_14034ce90
loc_14034cfca:
  14034cfca  movzx ebx, byte ptr [rsp + 0x98]
loc_14034cfd2:
  14034cfd2  inc esi
  14034cfd4  add r14, 8
  14034cfd8  cmp esi, 0x14
  14034cfdb  jl loc_14034ce90
  14034cfe1  mov rcx, qword ptr [r15]
  14034cfe4  test rcx, rcx
  14034cfe7  je loc_14034cff6
  14034cfe9  call 0x1404ea640                                     ; sub_1404ea640
  14034cfee  mov rbx, rax
  14034cff1  test rax, rax
  14034cff4  jne loc_14034d021
loc_14034cff6:
  14034cff6  cmp qword ptr [r15 + 8], 0
  14034cffb  je loc_14034d03c
  14034cffd  cmp qword ptr [r15 + 0x10], 0
  14034d002  je loc_14034d03c
  14034d004  mov dl, 1
  14034d006  lea rcx, [r15 + 8]
  14034d00a  call 0x1404ea650                                     ; sub_1404ea650
  14034d00f  mov rbx, rax
  14034d012  test rax, rax
  14034d015  je loc_14034d03c
  14034d017  mov rax, qword ptr [rax + 0xa8]
  14034d01e  mov qword ptr [r15], rax
loc_14034d021:
  14034d021  cmp byte ptr [rbx + 0xcb], 0
  14034d028  jne loc_14034d03c
  14034d02a  mov rax, qword ptr [rbx]
  14034d02d  mov edx, 0xacffc0a6
  14034d032  mov rcx, rbx
  14034d035  call qword ptr [rax + 0x10]
  14034d038  test al, al
  14034d03a  jne loc_14034d03e
loc_14034d03c:
  14034d03c  xor ebx, ebx
loc_14034d03e:
  14034d03e  lea r8, [rip + 0x4e14fb]                             ; 0x14082e540 "FightAnimDeck"
  14034d045  mov rdx, rbx
  14034d048  lea rcx, [rsp + 0xa0]
  14034d050  call 0x1400c23d0                                     ; task_parent
  14034d055  mov rsi, rax
  14034d058  call 0x1403a41f0                                     ; game_alloc
  14034d05d  mov rdi, rax
  14034d060  mov rcx, qword ptr [rax]
  14034d063  mov r9, qword ptr [rcx + 8]
  14034d067  lea r8, [rsp + 0xa0]
  14034d06f  mov edx, 0x228
  14034d074  mov rcx, rax
  14034d077  call r9
  14034d07a  mov rbx, rax
  14034d07d  test rax, rax
  14034d080  je loc_14034d09f
  14034d082  xor edx, edx
  14034d084  mov r8d, 0x228
  14034d08a  mov rcx, rax
  14034d08d  call 0x14060281e                                     ; sub_140602800+0x1e
  14034d092  mov rcx, rbx
  14034d095  call 0x14034c200                                     ; sub_14034c200
  14034d09a  mov rbx, rax
  14034d09d  jmp loc_14034d0a1
loc_14034d09f:
  14034d09f  xor ebx, ebx
loc_14034d0a1:
  14034d0a1  mov r9, rdi
  14034d0a4  lea r8, [rsp + 0xa0]
  14034d0ac  mov rdx, rbx
  14034d0af  mov rcx, rsi
  14034d0b2  call 0x1404eee80                                     ; task_add
  14034d0b7  mov rdx, rbx
  14034d0ba  mov rcx, rsi
  14034d0bd  call 0x1404ef0f0                                     ; task_start
  14034d0c2  mov rcx, qword ptr [rbx + 0xa8]
  14034d0c9  mov qword ptr [r15 + 0x1058], rcx
  14034d0d0  movups xmm0, xmmword ptr [rbx + 0xb0]
  14034d0d7  movups xmmword ptr [r15 + 0x1060], xmm0
  14034d0df  test rcx, rcx
  14034d0e2  je loc_14034d0f1
  14034d0e4  call 0x1404ea640                                     ; sub_1404ea640
  14034d0e9  mov rbx, rax
  14034d0ec  test rax, rax
  14034d0ef  jne loc_14034d12d
loc_14034d0f1:
  14034d0f1  cmp qword ptr [r15 + 0x1060], 0
  14034d0f9  je loc_14034d180
  14034d0ff  cmp qword ptr [r15 + 0x1068], 0
  14034d107  je loc_14034d180
  14034d109  mov dl, 1
  14034d10b  lea rcx, [r15 + 0x1060]
  14034d112  call 0x1404ea650                                     ; sub_1404ea650
  14034d117  mov rbx, rax
  14034d11a  test rax, rax
  14034d11d  je loc_14034d180
  14034d11f  mov rax, qword ptr [rax + 0xa8]
  14034d126  mov qword ptr [r15 + 0x1058], rax
loc_14034d12d:
  14034d12d  cmp byte ptr [rbx + 0xcb], 0
  14034d134  jne loc_14034d180
  14034d136  mov rax, qword ptr [rbx]
  14034d139  mov edx, 0x471273c7
  14034d13e  mov rcx, rbx
  14034d141  call qword ptr [rax + 0x10]
  14034d144  mov esi, dword ptr [rsp + 0x20]
  14034d148  test al, al
  14034d14a  je loc_14034d184
  14034d14c  test rbx, rbx
  14034d14f  je loc_14034d184
  14034d151  movzx edx, si
  14034d154  mov rcx, rbx
  14034d157  call 0x14010fa20                                     ; sub_14010fa20
  14034d15c  mov rcx, qword ptr [rsp + 0x30]
  14034d161  add rcx, 0x118
  14034d168  call 0x1402cec20                                     ; sub_1402cec20
  14034d16d  mov dword ptr [rsp + 0x28], eax
  14034d171  lea rdx, [rsp + 0x28]
  14034d176  mov rcx, rbx
  14034d179  call 0x14010fa10                                     ; sub_14010fa10
  14034d17e  jmp loc_14034d184
loc_14034d180:
  14034d180  mov esi, dword ptr [rsp + 0x20]
loc_14034d184:
  14034d184  mov rbx, qword ptr [rip + 0x8b0265]                  ; 0x140bfd3f0 g_game
  14034d18b  test rbx, rbx
  14034d18e  je loc_14034d1f5
  14034d190  mov rcx, qword ptr [rbx + 0x1e0]
  14034d197  test rcx, rcx
  14034d19a  je loc_14034d1a9
  14034d19c  call 0x1404ea640                                     ; sub_1404ea640
  14034d1a1  mov rdi, rax
  14034d1a4  test rax, rax
  14034d1a7  jne loc_14034d1da
loc_14034d1a9:
  14034d1a9  lea rcx, [rbx + 0x1e8]
  14034d1b0  cmp qword ptr [rcx], 0
  14034d1b4  je loc_14034d1f5
  14034d1b6  cmp qword ptr [rcx + 8], 0
  14034d1bb  je loc_14034d1f5
  14034d1bd  mov dl, 1
  14034d1bf  call 0x1404ea650                                     ; sub_1404ea650
  14034d1c4  mov rdi, rax
  14034d1c7  test rax, rax
  14034d1ca  je loc_14034d1f5
  14034d1cc  mov rax, qword ptr [rax + 0xa8]
  14034d1d3  mov qword ptr [rbx + 0x1e0], rax
loc_14034d1da:
  14034d1da  cmp byte ptr [rdi + 0xcb], 0
  14034d1e1  jne loc_14034d1f5
  14034d1e3  mov rax, qword ptr [rdi]
  14034d1e6  mov edx, 0x741a063a
  14034d1eb  mov rcx, rdi
  14034d1ee  call qword ptr [rax + 0x10]
  14034d1f1  test al, al
  14034d1f3  jne loc_14034d1f7
loc_14034d1f5:
  14034d1f5  xor edi, edi
loc_14034d1f7:
  14034d1f7  mov rcx, qword ptr [r15]
  14034d1fa  test rcx, rcx
  14034d1fd  je loc_14034d20c
  14034d1ff  call 0x1404ea640                                     ; sub_1404ea640
  14034d204  mov rbx, rax
  14034d207  test rax, rax
  14034d20a  jne loc_14034d237
loc_14034d20c:
  14034d20c  cmp qword ptr [r15 + 8], 0
  14034d211  je loc_14034d257
  14034d213  cmp qword ptr [r15 + 0x10], 0
  14034d218  je loc_14034d257
  14034d21a  mov dl, 1
  14034d21c  lea rcx, [r15 + 8]
  14034d220  call 0x1404ea650                                     ; sub_1404ea650
  14034d225  mov rbx, rax
  14034d228  test rax, rax
  14034d22b  je loc_14034d257
  14034d22d  mov rax, qword ptr [rax + 0xa8]
  14034d234  mov qword ptr [r15], rax
loc_14034d237:
  14034d237  cmp byte ptr [rbx + 0xcb], 0
  14034d23e  jne loc_14034d257
  14034d240  mov rax, qword ptr [rbx]
  14034d243  mov edx, 0xacffc0a6
  14034d248  mov rcx, rbx
  14034d24b  call qword ptr [rax + 0x10]
  14034d24e  test al, al
  14034d250  je loc_14034d257
  14034d252  xor r12d, r12d
  14034d255  jmp loc_14034d25d
loc_14034d257:
  14034d257  xor r12d, r12d
  14034d25a  mov ebx, r12d
loc_14034d25d:
  14034d25d  lea r9, [r15 + 0x1070]
  14034d264  mov r8d, 8
  14034d26a  mov rdx, rbx
  14034d26d  mov rcx, rdi
  14034d270  call 0x140153b90                                     ; sub_140153b90
  14034d275  mov r13, qword ptr [rsp + 0x90]
  14034d27d  test al, al
  14034d27f  je loc_14034d2af
  14034d281  mov rax, qword ptr [rsp + 0x38]
  14034d286  shl rax, 5
  14034d28a  mov qword ptr [rax + r13 + 0x2b34], 0
  14034d296  mov dword ptr [rax + r13 + 0x2b30], r12d
  14034d29e  mov dword ptr [rax + r13 + 0x2b40], r12d
  14034d2a6  mov byte ptr [rax + r13 + 0x2b3c], 1
loc_14034d2af:
  14034d2af  inc esi
  14034d2b1  mov dword ptr [rsp + 0x20], esi
  14034d2b5  cmp esi, 2
  14034d2b8  movzx ebx, byte ptr [rsp + 0x98]
  14034d2c0  jl loc_14034ce00
  14034d2c6  mov ecx, 1
  14034d2cb  call 0x14027ff00                                     ; pad_key_holder
  14034d2d0  mov r9, rax
  14034d2d3  lea rcx, [r13 + 0x870]
  14034d2da  mov r8d, 0xa
  14034d2e0  lea rdx, [rip + 0x880249]                            ; 0x140bcd530
  14034d2e7  call 0x1402bca60                                     ; sub_1402bca60
  14034d2ec  call 0x1400861f0                                     ; fight_res
  14034d2f1  mov rcx, rax
  14034d2f4  call 0x140154190                                     ; sub_140154190
  14034d2f9  mov r9, rax
  14034d2fc  lea rcx, [r13 + 0x2be8]
  14034d303  mov r8d, 0xa
  14034d309  lea rdx, [rip + 0x880390]                            ; 0x140bcd6a0 field_world_anim_table
  14034d310  add rsp, 0x48
  14034d314  pop r15
  14034d316  pop r14
  14034d318  pop r13
  14034d31a  pop r12
  14034d31c  pop rdi
  14034d31d  pop rsi
  14034d31e  pop rbp
  14034d31f  pop rbx
  14034d320  jmp 0x1402bca90                                      ; animctl_setup
