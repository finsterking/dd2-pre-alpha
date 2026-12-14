=== build cmp 1c7ea7 table 1c80e0
  1c7e77: js 0x1401c7e62
  1c7e7a: xchg edx, eax
  1c7e7b: cld 
  1c7e7c: or al, byte ptr [rax]
  1c7e7e: lea rcx, [rbp + 0x78]
  1c7e82: call 0x140276cf0
  1c7e87: movsx ecx, ax
  1c7e8a: mov eax, 7
  1c7e8f: sub eax, ecx
  1c7e91: imul ebx, eax, 0x186a0
  1c7e97: lea rcx, [rbp + 0x78]
  1c7e9b: call 0x1402768c0
  1c7ea0: add ebx, eax
  1c7ea2: jmp 0x1401c7f42
-- case 0 @ 1c7ec6
  1c7ec6: mov r8d, edi
  1c7ec9: mov edx, 0x12
  1c7ece: mov ecx, 0x90
  1c7ed3: call 0x140280150
  1c7ed8: movzx ebx, word ptr [rax + 0x22]
  1c7edc: jmp 0x1401c7f42
-- case 1 @ 1c7ede
  1c7ede: mov r8d, edi
  1c7ee1: mov edx, 0x10
  1c7ee6: mov ecx, 0x90
  1c7eeb: call 0x140280150
  1c7ef0: mov ebx, dword ptr [rax + 0x2c]
  1c7ef3: jmp 0x1401c7f42
-- case 2 @ 1c7ede
  1c7ede: mov r8d, edi
  1c7ee1: mov edx, 0x10
  1c7ee6: mov ecx, 0x90
  1c7eeb: call 0x140280150
  1c7ef0: mov ebx, dword ptr [rax + 0x2c]
  1c7ef3: jmp 0x1401c7f42
-- case 3 @ 1c7ef5
  1c7ef5: mov r8d, edi
  1c7ef8: mov edx, 0x11
  1c7efd: mov ecx, 0x90
  1c7f02: call 0x140280150
  1c7f07: mov ebx, dword ptr [rax + 4]
  1c7f0a: jmp 0x1401c7f42
-- case 4 @ 1c7f0c
  1c7f0c: mov r8d, edi
  1c7f0f: mov edx, 0x15
  1c7f14: mov ecx, 0x90
  1c7f19: call 0x140280150
  1c7f1e: movzx ebx, word ptr [rax + 2]
  1c7f22: jmp 0x1401c7f42
-- case 5 @ 1c7f24
  1c7f24: mov r8d, edi
  1c7f27: mov edx, 0x16
  1c7f2c: mov ecx, 0x90
  1c7f31: call 0x140280150
  1c7f36: movzx ebx, word ptr [rax + 2]
  1c7f3a: jmp 0x1401c7f42
-- case 6 @ 1c7e7e
  1c7e7e: lea rcx, [rbp + 0x78]
  1c7e82: call 0x140276cf0
  1c7e87: movsx ecx, ax
  1c7e8a: mov eax, 7
  1c7e8f: sub eax, ecx
  1c7e91: imul ebx, eax, 0x186a0
  1c7e97: lea rcx, [rbp + 0x78]
  1c7e9b: call 0x1402768c0
  1c7ea0: add ebx, eax
  1c7ea2: jmp 0x1401c7f42
-- case 7 @ 1c7f3c
  1c7f3c: mov ebx, edi
  1c7f3e: jmp 0x1401c7f42
=== count cmp 1c8463 table 1c84e4
  1c8433: rol byte ptr [rax + rax], 1
  1c8437: call 0x14004aad0
  1c843c: test al, al
  1c843e: je 0x1401c83f8
  1c8440: mov dword ptr [rbx + 0x11c], 1
  1c844a: mov byte ptr [rbx + 0x124], 1
  1c8451: mov dword ptr [rbx + 0x865c], ebp
  1c8457: jmp 0x1401c83f8
-- case 0 @ 1c847f
  1c847f: mov rcx, qword ptr [rip + 0xa34dea]
  1c8486: mov edx, 0xc
  1c848b: jmp 0x14006d030
-- case 1 @ 1c8490
  1c8490: mov rcx, qword ptr [rip + 0xa34dd9]
  1c8497: mov edx, 4
  1c849c: jmp 0x14006d030
-- case 2 @ 1c8490
  1c8490: mov rcx, qword ptr [rip + 0xa34dd9]
  1c8497: mov edx, 4
  1c849c: jmp 0x14006d030
-- case 3 @ 1c84a1
  1c84a1: mov rcx, qword ptr [rip + 0xa34dc8]
  1c84a8: mov edx, 3
  1c84ad: jmp 0x14006d030
-- case 4 @ 1c84b2
  1c84b2: mov rcx, qword ptr [rip + 0xa34db7]
  1c84b9: mov edx, 0xe
  1c84be: jmp 0x14006d030
-- case 5 @ 1c84c3
  1c84c3: mov rcx, qword ptr [rip + 0xa34da6]
  1c84ca: mov edx, 0xf
  1c84cf: jmp 0x14006d030
-- case 6 @ 1c84d4
  1c84d4: jmp 0x1401c8d80
-- case 7 @ 1c84d9
  1c84d9: mov r8d, 0x2f
  1c84df: mov eax, r8d
  1c84e2: ret 
=== owned cmp 1c8f74 table 1c9158
  1c8f44: ror byte ptr [rax - 0x75], 0x5c
  1c8f48: and al, 0x48
  1c8f4a: add rsp, 0x20
  1c8f4e: pop rdi
  1c8f4f: ret 
-- case 0 @ 1c8f3e
  1c8f3e: test r8d, r8d
  1c8f41: jne 0x1401c8f8c
  1c8f43: xor al, al
  1c8f45: mov rbx, qword ptr [rsp + 0x48]
  1c8f4a: add rsp, 0x20
  1c8f4e: pop rdi
  1c8f4f: ret 
-- case 1 @ 1c8f3e
  1c8f3e: test r8d, r8d
  1c8f41: jne 0x1401c8f8c
  1c8f43: xor al, al
  1c8f45: mov rbx, qword ptr [rsp + 0x48]
  1c8f4a: add rsp, 0x20
  1c8f4e: pop rdi
  1c8f4f: ret 
-- case 2 @ 1c8f3e
  1c8f3e: test r8d, r8d
  1c8f41: jne 0x1401c8f8c
  1c8f43: xor al, al
  1c8f45: mov rbx, qword ptr [rsp + 0x48]
  1c8f4a: add rsp, 0x20
  1c8f4e: pop rdi
  1c8f4f: ret 
-- case 3 @ 1c8f3e
  1c8f3e: test r8d, r8d
  1c8f41: jne 0x1401c8f8c
  1c8f43: xor al, al
  1c8f45: mov rbx, qword ptr [rsp + 0x48]
  1c8f4a: add rsp, 0x20
  1c8f4e: pop rdi
  1c8f4f: ret 
-- case 4 @ 1c8f3e
  1c8f3e: test r8d, r8d
  1c8f41: jne 0x1401c8f8c
  1c8f43: xor al, al
  1c8f45: mov rbx, qword ptr [rsp + 0x48]
  1c8f4a: add rsp, 0x20
  1c8f4e: pop rdi
  1c8f4f: ret 
-- case 5 @ 1c8f3e
  1c8f3e: test r8d, r8d
  1c8f41: jne 0x1401c8f8c
  1c8f43: xor al, al
  1c8f45: mov rbx, qword ptr [rsp + 0x48]
  1c8f4a: add rsp, 0x20
  1c8f4e: pop rdi
  1c8f4f: ret 
-- case 6 @ 1c8f9e
  1c8f9e: mov edx, r8d
  1c8fa1: mov rcx, rbx
  1c8fa4: call 0x1401c8510
  1c8fa9: movsxd rcx, eax
  1c8fac: mov rax, qword ptr [rbx + 0x4028]
  1c8fb3: lea rdx, [rcx + rcx*2]
  1c8fb7: cmp dword ptr [rax + rdx*4 + 4], 1
  1c8fbc: setge r11b
  1c8fc0: movzx eax, r11b
  1c8fc4: mov rbx, qword ptr [rsp + 0x48]
  1c8fc9: add rsp, 0x20
  1c8fcd: pop rdi
  1c8fce: ret 
-- case 7 @ 1c8fcf
  1c8fcf: cmp r8d, 0x24
  1c8fd3: jne 0x1401c8fe4
  1c8fd5: mov rbx, qword ptr [rsp + 0x48]
  1c8fda: add rsp, 0x20
  1c8fde: pop rdi
  1c8fdf: jmp 0x14028bbe0
=== select cmp 1c9967 table 1c9cf4
  1c9937: cmove eax, ebp
  1c993a: lea edx, [rax + rcx]
  1c993d: mov rcx, rdi
  1c9940: call 0x1401c8ef0
  1c9945: test al, al
  1c9947: je 0x1401c9cd4
  1c994d: mov ecx, dword ptr [rdi + 0x8fa8]
  1c9953: mov eax, esi
  1c9955: cmp ecx, 2
  1c9958: jl 0x1401c9965
  1c995a: cmp dword ptr [rdi + 0x4380], 2
  1c9961: cmove eax, r13d
  1c9965: add ecx, eax
  1c9967: cmp ecx, 7
  1c996a: ja 0x1401c9b0b
  1c9970: movsxd rax, ecx
  1c9973: lea rdx, [rip - 0x1c997a]
  1c997a: mov ecx, dword ptr [rdx + rax*4 + 0x1c9cf4]
  1c9981: add rcx, rdx
  1c9984: jmp rcx
-- case 0 @ 1c9986
  1c9986: mov rdx, qword ptr [rdi + rbp*8 + 0x43a8]
  1c998e: lea rcx, [rdi + 0x4130]
  1c9995: mov edx, dword ptr [rdx + r14*4]
  1c9999: call 0x1402cfe60
  1c999e: mov byte ptr [rdi + 0x8fb1], r13b
  1c99a5: jmp 0x1401c9cd4
-- case 1 @ 1c99aa
  1c99aa: mov rbx, qword ptr [rdi + rbp*8 + 0x43a8]
  1c99b2: lea rcx, [rdi + 0x4130]
  1c99b9: call 0x140190530
  1c99be: cmp eax, dword ptr [rbx + r14*4]
  1c99c2: jne 0x1401c99de
  1c99c4: lea rcx, [rdi + 0x4130]
  1c99cb: call 0x1402cec20
  1c99d0: mov edx, eax
  1c99d2: lea rcx, [rdi + 0x4130]
  1c99d9: call 0x1402d04b0
  1c99de: mov rdx, qword ptr [rdi + rbp*8 + 0x43a8]
  1c99e6: lea rcx, [rdi + 0x4130]
  1c99ed: mov edx, dword ptr [rdx + r14*4]
  1c99f1: call 0x1402d03e0
  1c99f6: mov byte ptr [rdi + 0x8fb1], r13b
  1c99fd: jmp 0x1401c9cd4
-- case 2 @ 1c9a02
  1c9a02: mov rbx, qword ptr [rdi + rbp*8 + 0x43a8]
  1c9a0a: lea rcx, [rdi + 0x4130]
  1c9a11: call 0x1402cec20
  1c9a16: cmp eax, dword ptr [rbx + r14*4]
  1c9a1a: jne 0x1401c9a36
  1c9a1c: lea rcx, [rdi + 0x4130]
  1c9a23: call 0x140190530
  1c9a28: mov edx, eax
  1c9a2a: lea rcx, [rdi + 0x4130]
  1c9a31: call 0x1402d03e0
  1c9a36: mov rdx, qword ptr [rdi + rbp*8 + 0x43a8]
  1c9a3e: lea rcx, [rdi + 0x4130]
  1c9a45: mov edx, dword ptr [rdx + r14*4]
  1c9a49: call 0x1402d04b0
  1c9a4e: mov byte ptr [rdi + 0x8fb1], r13b
  1c9a55: jmp 0x1401c9cd4
-- case 3 @ 1c9a5a
  1c9a5a: mov rdx, qword ptr [rdi + rbp*8 + 0x43a8]
  1c9a62: lea rcx, [rdi + 0x4130]
  1c9a69: mov edx, dword ptr [rdx + r14*4]
  1c9a6d: call 0x1402d0450
  1c9a72: mov byte ptr [rdi + 0x8fb1], r13b
  1c9a79: jmp 0x1401c9cd4
-- case 4 @ 1c9a7e
  1c9a7e: mov rdx, qword ptr [rdi + rbp*8 + 0x43a8]
  1c9a86: lea rcx, [rdi + 0x4130]
  1c9a8d: mov edx, dword ptr [rdx + r14*4]
  1c9a91: call 0x1402d0520
  1c9a96: mov byte ptr [rdi + 0x8fb1], r13b
  1c9a9d: jmp 0x1401c9cd4
-- case 5 @ 1c9aa2
  1c9aa2: mov rdx, qword ptr [rdi + rbp*8 + 0x43a8]
  1c9aaa: lea rcx, [rdi + 0x4130]
  1c9ab1: mov edx, dword ptr [rdx + r14*4]
  1c9ab5: call 0x1402d0460
  1c9aba: mov byte ptr [rdi + 0x8fb1], r13b
  1c9ac1: jmp 0x1401c9cd4
-- case 6 @ 1c9ac6
  1c9ac6: lea rcx, [rdi + 0x4130]
  1c9acd: call 0x1402ce620
  1c9ad2: cmp eax, r15d
  1c9ad5: lea rcx, [rdi + 0x4130]
  1c9adc: cmovne esi, r15d
  1c9ae0: mov edx, esi
  1c9ae2: call 0x14014a410
  1c9ae7: mov byte ptr [rdi + 0x8fb1], r13b
  1c9aee: jmp 0x1401c9cd4
-- case 7 @ 1c9af3
  1c9af3: mov rdx, qword ptr [rdi + rbp*8 + 0x43a8]
  1c9afb: lea rcx, [rdi + 0x4130]
  1c9b02: mov edx, dword ptr [rdx + r14*4]
  1c9b06: call 0x1402cfe80
  1c9b0b: mov byte ptr [rdi + 0x8fb1], r13b
  1c9b12: jmp 0x1401c9cd4
=== grid cmp 1ca2ef table 1cb358
  1ca2bf: mov edx, 0x149
  1ca2c4: mov rbx, qword ptr [rbp - 0x50]
  1ca2c8: mov rcx, rbx
  1ca2cb: call 0x1403b82a0
  1ca2d0: mov r12, rax
  1ca2d3: mov edx, 0xf0
  1ca2d8: mov r13, qword ptr [rbp - 0x20]
  1ca2dc: mov rcx, r13
  1ca2df: call 0x1403b82a0
  1ca2e4: mov rdi, rax
  1ca2e7: mov rcx, r14
  1ca2ea: call 0x1401c8d50
  1ca2ef: cmp eax, 7
  1ca2f2: ja 0x1401caf95
  1ca2f8: movsxd rcx, eax
  1ca2fb: lea rax, [rip - 0x1ca302]
  1ca302: mov edx, dword ptr [rax + rcx*4 + 0x1cb358]
  1ca309: add rdx, rax
  1ca30c: jmp rdx
-- case 0 @ 1ca30e
  1ca30e: mov edx, 0x66
  1ca313: mov rcx, rbx
  1ca316: call 0x1403b82a0
  1ca31b: mov rbx, rax
  1ca31e: mov r8d, 0xc
  1ca324: lea rdx, [rbp - 0x18]
  1ca328: mov rcx, qword ptr [rip + 0xa32f41]
  1ca32f: call 0x14006d110
  1ca334: movups xmm3, xmmword ptr [rbp - 0x80]
  1ca338: movups xmmword ptr [rsp + 0x60], xmm3
  1ca33d: movups xmm0, xmmword ptr [rbp - 0x70]
  1ca341: movups xmmword ptr [rsp + 0x70], xmm0
  1ca346: movsx ecx, word ptr [rbx + 0xc]
  1ca34a: movd xmm2, ecx
  1ca34e: cvtdq2ps xmm2, xmm2
  1ca351: divss xmm2, dword ptr [rbp - 0x18]
  1ca356: movsx ecx, word ptr [rdi + 0xc]
  1ca35a: movd xmm0, ecx
  1ca35e: cvtdq2ps xmm0, xmm0
  1ca361: mulss xmm2, xmm0
  1ca365: movsx eax, word ptr [r12 + 0xc]
  1ca36b: movd xmm1, eax
  1ca36f: cvtdq2ps xmm1, xmm1
  1ca372: divss xmm2, xmm1
  1ca376: shufps xmm3, xmm3, 0xaa
  1ca37a: mulss xmm2, xmm3
  1ca37e: movss dword ptr [rsp + 0x68], xmm2
  1ca384: movsx eax, word ptr [rbx + 0xe]
  1ca388: movd xmm2, eax
  1ca38c: cvtdq2ps xmm2, xmm2
  1ca38f: divss xmm2, dword ptr [rbp - 0x14]
  1ca394: movsx eax, word ptr [rdi + 0xe]
  1ca398: movd xmm0, eax
  1ca39c: cvtdq2ps xmm0, xmm0
  1ca39f: mulss xmm2, xmm0
  1ca3a3: movsx eax, word ptr [r12 + 0xe]
  1ca3a9: movd xmm1, eax
  1ca3ad: cvtdq2ps xmm1, xmm1
  1ca3b0: divss xmm2, xmm1
  1ca3b4: movss xmm0, dword ptr [rsp + 0x6c]
-- case 1 @ 1ca434
  1ca434: mov edx, 0x67
  1ca439: mov rcx, rbx
  1ca43c: call 0x1403b82a0
  1ca441: mov rbx, rax
  1ca444: mov r8d, 4
  1ca44a: lea rdx, [rbp - 0x10]
  1ca44e: mov rcx, qword ptr [rip + 0xa32e1b]
  1ca455: call 0x14006d110
  1ca45a: movups xmm2, xmmword ptr [rbp - 0x80]
  1ca45e: movups xmmword ptr [rsp + 0x60], xmm2
  1ca463: movups xmm0, xmmword ptr [rbp - 0x70]
  1ca467: movups xmmword ptr [rsp + 0x70], xmm0
  1ca46c: movsx eax, word ptr [rdi + 0xc]
  1ca470: movd xmm1, eax
  1ca474: cvtdq2ps xmm1, xmm1
  1ca477: movsx eax, word ptr [r12 + 0xc]
  1ca47d: movd xmm0, eax
  1ca481: cvtdq2ps xmm0, xmm0
  1ca484: divss xmm1, xmm0
  1ca488: shufps xmm2, xmm2, 0xaa
  1ca48c: mulss xmm1, xmm2
  1ca490: movss dword ptr [rsp + 0x68], xmm1
  1ca496: movsx eax, word ptr [rdi + 0xe]
  1ca49a: movd xmm2, eax
  1ca49e: cvtdq2ps xmm2, xmm2
  1ca4a1: movsx eax, word ptr [r12 + 0xe]
  1ca4a7: movd xmm0, eax
  1ca4ab: cvtdq2ps xmm0, xmm0
  1ca4ae: divss xmm2, xmm0
  1ca4b2: movss xmm1, dword ptr [rsp + 0x6c]
  1ca4b8: mulss xmm1, xmm2
  1ca4bc: movss dword ptr [rsp + 0x6c], xmm1
  1ca4c2: mov edx, 0xd6
  1ca4c7: mov rcx, r13
  1ca4ca: call 0x1403b82a0
  1ca4cf: movss xmm2, dword ptr [rsp + 0x60]
  1ca4d5: movss xmm3, dword ptr [rsp + 0x64]
  1ca4db: test rax, rax
  1ca4de: je 0x1401ca4fe
  1ca4e0: movsx ecx, word ptr [rax + 8]
-- case 2 @ 1ca641
  1ca641: mov edx, 0x67
  1ca646: mov rcx, rbx
  1ca649: call 0x1403b82a0
  1ca64e: mov rbx, rax
  1ca651: mov r8d, 4
  1ca657: lea rdx, [rbp - 8]
  1ca65b: mov rcx, qword ptr [rip + 0xa32c0e]
  1ca662: call 0x14006d110
  1ca667: movups xmm2, xmmword ptr [rbp - 0x80]
  1ca66b: movups xmmword ptr [rsp + 0x60], xmm2
  1ca670: movups xmm0, xmmword ptr [rbp - 0x70]
  1ca674: movups xmmword ptr [rsp + 0x70], xmm0
  1ca679: movsx eax, word ptr [rdi + 0xc]
  1ca67d: movd xmm1, eax
  1ca681: cvtdq2ps xmm1, xmm1
  1ca684: movsx eax, word ptr [r12 + 0xc]
  1ca68a: movd xmm0, eax
  1ca68e: cvtdq2ps xmm0, xmm0
  1ca691: divss xmm1, xmm0
  1ca695: shufps xmm2, xmm2, 0xaa
  1ca699: mulss xmm1, xmm2
  1ca69d: movss dword ptr [rsp + 0x68], xmm1
  1ca6a3: movsx eax, word ptr [rdi + 0xe]
  1ca6a7: movd xmm2, eax
  1ca6ab: cvtdq2ps xmm2, xmm2
  1ca6ae: movsx eax, word ptr [r12 + 0xe]
  1ca6b4: movd xmm0, eax
  1ca6b8: cvtdq2ps xmm0, xmm0
  1ca6bb: divss xmm2, xmm0
  1ca6bf: movss xmm1, dword ptr [rsp + 0x6c]
  1ca6c5: mulss xmm1, xmm2
  1ca6c9: movss dword ptr [rsp + 0x6c], xmm1
  1ca6cf: mov edx, 0xd6
  1ca6d4: mov rcx, r13
  1ca6d7: call 0x1403b82a0
  1ca6dc: movss xmm2, dword ptr [rsp + 0x60]
  1ca6e2: movss xmm3, dword ptr [rsp + 0x64]
  1ca6e8: test rax, rax
  1ca6eb: je 0x1401ca70b
  1ca6ed: movsx ecx, word ptr [rax + 8]
-- case 3 @ 1ca7b9
  1ca7b9: mov edx, 0x6c
  1ca7be: mov rcx, rbx
  1ca7c1: call 0x1403b82a0
  1ca7c6: mov rbx, rax
  1ca7c9: mov r8d, 3
  1ca7cf: lea rdx, [rbp]
  1ca7d3: mov rcx, qword ptr [rip + 0xa32a96]
  1ca7da: call 0x14006d110
  1ca7df: movups xmm2, xmmword ptr [rbp - 0x80]
  1ca7e3: movups xmmword ptr [rsp + 0x60], xmm2
  1ca7e8: movups xmm0, xmmword ptr [rbp - 0x70]
  1ca7ec: movups xmmword ptr [rsp + 0x70], xmm0
  1ca7f1: movsx eax, word ptr [rdi + 0xc]
  1ca7f5: movd xmm1, eax
  1ca7f9: cvtdq2ps xmm1, xmm1
  1ca7fc: movsx eax, word ptr [r12 + 0xc]
  1ca802: movd xmm0, eax
  1ca806: cvtdq2ps xmm0, xmm0
  1ca809: divss xmm1, xmm0
  1ca80d: shufps xmm2, xmm2, 0xaa
  1ca811: mulss xmm1, xmm2
  1ca815: movss dword ptr [rsp + 0x68], xmm1
  1ca81b: movsx eax, word ptr [rdi + 0xe]
  1ca81f: movd xmm2, eax
  1ca823: cvtdq2ps xmm2, xmm2
  1ca826: movsx eax, word ptr [r12 + 0xe]
  1ca82c: movd xmm0, eax
  1ca830: cvtdq2ps xmm0, xmm0
  1ca833: divss xmm2, xmm0
  1ca837: movss xmm1, dword ptr [rsp + 0x6c]
  1ca83d: mulss xmm1, xmm2
  1ca841: movss dword ptr [rsp + 0x6c], xmm1
  1ca847: mov edx, 0xd8
  1ca84c: mov rcx, r13
  1ca84f: call 0x1403b82a0
  1ca854: movss xmm2, dword ptr [rsp + 0x60]
  1ca85a: movss xmm3, dword ptr [rsp + 0x64]
  1ca860: test rax, rax
  1ca863: je 0x1401ca883
  1ca865: movsx ecx, word ptr [rax + 8]
-- case 4 @ 1ca9c6
  1ca9c6: mov edx, 0x6a
  1ca9cb: mov rcx, rbx
  1ca9ce: call 0x1403b82a0
  1ca9d3: mov rbx, rax
  1ca9d6: mov r8d, 0xe
  1ca9dc: lea rdx, [rbp + 8]
  1ca9e0: mov rcx, qword ptr [rip + 0xa32889]
  1ca9e7: call 0x14006d110
  1ca9ec: movups xmm3, xmmword ptr [rbp - 0x80]
  1ca9f0: movups xmmword ptr [rsp + 0x60], xmm3
  1ca9f5: movups xmm0, xmmword ptr [rbp - 0x70]
  1ca9f9: movups xmmword ptr [rsp + 0x70], xmm0
  1ca9fe: movsx ecx, word ptr [rbx + 0xc]
  1caa02: movd xmm2, ecx
  1caa06: cvtdq2ps xmm2, xmm2
  1caa09: divss xmm2, dword ptr [rbp + 8]
  1caa0e: movsx ecx, word ptr [rdi + 0xc]
  1caa12: movd xmm0, ecx
  1caa16: cvtdq2ps xmm0, xmm0
  1caa19: mulss xmm2, xmm0
  1caa1d: movsx eax, word ptr [r12 + 0xc]
  1caa23: movd xmm1, eax
  1caa27: cvtdq2ps xmm1, xmm1
  1caa2a: divss xmm2, xmm1
  1caa2e: shufps xmm3, xmm3, 0xaa
  1caa32: mulss xmm2, xmm3
  1caa36: movss dword ptr [rsp + 0x68], xmm2
  1caa3c: movsx eax, word ptr [rbx + 0xe]
  1caa40: movd xmm2, eax
  1caa44: cvtdq2ps xmm2, xmm2
  1caa47: divss xmm2, dword ptr [rbp + 0xc]
  1caa4c: movsx eax, word ptr [rdi + 0xe]
  1caa50: movd xmm0, eax
  1caa54: cvtdq2ps xmm0, xmm0
  1caa57: mulss xmm2, xmm0
  1caa5b: movsx eax, word ptr [r12 + 0xe]
  1caa61: movd xmm1, eax
  1caa65: cvtdq2ps xmm1, xmm1
  1caa68: divss xmm2, xmm1
  1caa6c: movss xmm0, dword ptr [rsp + 0x6c]
-- case 5 @ 1caae6
  1caae6: mov edx, 0x6b
  1caaeb: mov rcx, rbx
  1caaee: call 0x1403b82a0
  1caaf3: mov rbx, rax
  1caaf6: mov r8d, 0xe
  1caafc: lea rdx, [rbp + 0x10]
  1cab00: mov rcx, qword ptr [rip + 0xa32769]
  1cab07: call 0x14006d110
  1cab0c: movups xmm3, xmmword ptr [rbp - 0x80]
  1cab10: movups xmmword ptr [rsp + 0x60], xmm3
  1cab15: movups xmm0, xmmword ptr [rbp - 0x70]
  1cab19: movups xmmword ptr [rsp + 0x70], xmm0
  1cab1e: movsx ecx, word ptr [rbx + 0xc]
  1cab22: movd xmm2, ecx
  1cab26: cvtdq2ps xmm2, xmm2
  1cab29: divss xmm2, dword ptr [rbp + 0x10]
  1cab2e: movsx ecx, word ptr [rdi + 0xc]
  1cab32: movd xmm0, ecx
  1cab36: cvtdq2ps xmm0, xmm0
  1cab39: mulss xmm2, xmm0
  1cab3d: movsx eax, word ptr [r12 + 0xc]
  1cab43: movd xmm1, eax
  1cab47: cvtdq2ps xmm1, xmm1
  1cab4a: divss xmm2, xmm1
  1cab4e: shufps xmm3, xmm3, 0xaa
  1cab52: mulss xmm2, xmm3
  1cab56: movss dword ptr [rsp + 0x68], xmm2
  1cab5c: movsx eax, word ptr [rbx + 0xe]
  1cab60: movd xmm2, eax
  1cab64: cvtdq2ps xmm2, xmm2
  1cab67: divss xmm2, dword ptr [rbp + 0x14]
  1cab6c: movsx eax, word ptr [rdi + 0xe]
  1cab70: movd xmm0, eax
  1cab74: cvtdq2ps xmm0, xmm0
  1cab77: mulss xmm2, xmm0
  1cab7b: movsx eax, word ptr [r12 + 0xe]
  1cab81: movd xmm1, eax
  1cab85: cvtdq2ps xmm1, xmm1
  1cab88: divss xmm2, xmm1
  1cab8c: movss xmm0, dword ptr [rsp + 0x6c]
-- case 6 @ 1cac06
  1cac06: mov edx, 0x65
  1cac0b: mov rcx, rbx
  1cac0e: call 0x1403b82a0
  1cac13: mov r12, rax
  1cac16: mov edx, 0x149
  1cac1b: mov rcx, rbx
  1cac1e: call 0x1403b82a0
  1cac23: mov rbx, rax
  1cac26: mov r8d, 1
  1cac2c: lea rdx, [rbp + 0x18]
  1cac30: mov rcx, qword ptr [rip + 0xa32631]
  1cac37: call 0x14006a510
  1cac3c: movups xmm3, xmmword ptr [rbp - 0x80]
  1cac40: movups xmmword ptr [rsp + 0x60], xmm3
  1cac45: movups xmm0, xmmword ptr [rbp - 0x70]
  1cac49: movups xmmword ptr [rsp + 0x70], xmm0
  1cac4e: movsx eax, word ptr [rdi + 0xe]
  1cac52: movd xmm2, eax
  1cac56: cvtdq2ps xmm2, xmm2
  1cac59: movsx eax, word ptr [rbx + 0xe]
  1cac5d: movd xmm0, eax
  1cac61: cvtdq2ps xmm0, xmm0
  1cac64: divss xmm2, xmm0
  1cac68: movaps xmm1, xmm3
  1cac6b: shufps xmm1, xmm3, 0xff
  1cac6f: mulss xmm2, xmm1
  1cac73: movsx eax, word ptr [rdi + 0xc]
  1cac77: movd xmm1, eax
  1cac7b: cvtdq2ps xmm1, xmm1
  1cac7e: movsx eax, word ptr [rbx + 0xc]
  1cac82: movd xmm0, eax
  1cac86: cvtdq2ps xmm0, xmm0
  1cac89: divss xmm1, xmm0
  1cac8d: shufps xmm3, xmm3, 0xaa
  1cac91: mulss xmm1, xmm3
  1cac95: movss dword ptr [rsp + 0x68], xmm1
  1cac9b: movss dword ptr [rsp + 0x6c], xmm2
  1caca1: mov edx, 0xd4
  1caca6: mov rcx, r13
  1caca9: call 0x1403b82a0
-- case 7 @ 1caea7
  1caea7: mov edx, 0x64
  1caeac: mov rcx, rbx
  1caeaf: call 0x1403b82a0
  1caeb4: mov rbx, rax
  1caeb7: mov r8d, 0xd
  1caebd: lea rdx, [rbp + 0x48]
  1caec1: mov rcx, qword ptr [rip + 0xa323a8]
  1caec8: call 0x14006d110
  1caecd: movups xmm3, xmmword ptr [rbp - 0x80]
  1caed1: movups xmmword ptr [rsp + 0x60], xmm3
  1caed6: movups xmm0, xmmword ptr [rbp - 0x70]
  1caeda: movups xmmword ptr [rsp + 0x70], xmm0
  1caedf: movsx eax, word ptr [rbx + 0xe]
  1caee3: movd xmm2, eax
  1caee7: cvtdq2ps xmm2, xmm2
  1caeea: divss xmm2, dword ptr [rbp + 0x4c]
  1caeef: movsx eax, word ptr [rdi + 0xe]
  1caef3: movd xmm0, eax
  1caef7: cvtdq2ps xmm0, xmm0
  1caefa: mulss xmm2, xmm0
  1caefe: movsx eax, word ptr [r12 + 0xe]
  1caf04: movd xmm1, eax
  1caf08: cvtdq2ps xmm1, xmm1
  1caf0b: divss xmm2, xmm1
  1caf0f: shufps xmm3, xmm3, 0xaa
  1caf13: mulss xmm3, xmm2
  1caf17: movss dword ptr [rsp + 0x68], xmm3
  1caf1d: movss xmm0, dword ptr [rsp + 0x6c]
  1caf23: mulss xmm0, xmm2
  1caf27: movss dword ptr [rsp + 0x6c], xmm0
  1caf2d: mov edx, 0x64
  1caf32: mov rcx, qword ptr [rbp - 0x50]
  1caf36: call 0x1403b82a0
  1caf3b: test rax, rax
  1caf3e: je 0x1401caf72
  1caf40: movsx ecx, word ptr [rax + 0xa]
  1caf44: movd xmm2, ecx
  1caf48: cvtdq2ps xmm2, xmm2
  1caf4b: addss xmm2, dword ptr [rsp + 0x64]
  1caf51: movsx eax, word ptr [rax + 8]
=== preview cmp 1cb5d2 table 1cb868
  1cb5a2: add ecx, dword ptr [rax - 0x73]
  1cb5a5: jg 0x1401cb590
  1cb5a8: push rsp
  1cb5a9: mov cl, 0xa
  1cb5ab: add byte ptr [rax - 0x173474b8], dl
  1cb5b1: wait 
  1cb5b2: xlatb 
  1cb5b3: .byte 0xff
  1cb5b4: dec dword ptr [rax + 0x63]
  1cb5b7: enter -0x72b8, 0x34
  1cb5bb: mov dword ptr [rbx + 0x439cf3bc], eax
  1cb5c1: add byte ptr [rax], al
  1cb5c3: add byte ptr [rdi], cl
  1cb5c5: mov gs, word ptr [rbp + 2]
  1cb5c8: add byte ptr [rax], al
  1cb5ca: mov rcx, rbx
  1cb5cd: call 0x1401c8d50
  1cb5d2: cmp eax, 7
  1cb5d5: ja 0x1401cb837
  1cb5db: cdqe 
-- case 0 @ 1cb5f0
  1cb5f0: cmp dword ptr [rbx + 0x8658], 0
  1cb5f7: je 0x1401cb61a
  1cb5f9: movsxd rax, edi
  1cb5fc: lea rcx, [rax + rax*2]
  1cb600: mov rax, qword ptr [rbx + rsi*8 + 0x43a8]
  1cb608: mov eax, dword ptr [rax + rcx*4]
  1cb60b: mov edx, 8
  1cb610: mov ecx, 0x90
  1cb615: jmp 0x1401cb7f8
-- case 1 @ 1cb635
  1cb635: cmp dword ptr [rbx + 0x8658], 0
  1cb63c: je 0x1401cb65f
  1cb63e: movsxd rax, edi
  1cb641: lea rcx, [rax + rax*2]
  1cb645: mov rax, qword ptr [rbx + rsi*8 + 0x43a8]
  1cb64d: mov eax, dword ptr [rax + rcx*4]
  1cb650: mov edx, 4
  1cb655: mov ecx, 0x90
  1cb65a: jmp 0x1401cb7f8
-- case 2 @ 1cb67a
  1cb67a: cmp dword ptr [rbx + 0x8658], 0
  1cb681: jne 0x1401cb63e
  1cb683: lea rcx, [rbx + 0x4130]
  1cb68a: call 0x140190530
  1cb68f: mov edx, 4
  1cb694: mov ecx, 0x90
  1cb699: jmp 0x1401cb7f8
-- case 3 @ 1cb69e
  1cb69e: cmp dword ptr [rbx + 0x8658], 0
  1cb6a5: je 0x1401cb6c8
  1cb6a7: movsxd rax, edi
  1cb6aa: lea rcx, [rax + rax*2]
  1cb6ae: mov rax, qword ptr [rbx + rsi*8 + 0x43a8]
  1cb6b6: mov eax, dword ptr [rax + rcx*4]
  1cb6b9: mov edx, 6
  1cb6be: mov ecx, 0x90
  1cb6c3: jmp 0x1401cb7f8
-- case 4 @ 1cb6e3
  1cb6e3: cmp dword ptr [rbx + 0x8658], 0
  1cb6ea: je 0x1401cb70d
  1cb6ec: movsxd rax, edi
  1cb6ef: lea rcx, [rax + rax*2]
  1cb6f3: mov rax, qword ptr [rbx + rsi*8 + 0x43a8]
  1cb6fb: mov eax, dword ptr [rax + rcx*4]
  1cb6fe: mov edx, 0xa
  1cb703: mov ecx, 0x90
  1cb708: jmp 0x1401cb7f8
-- case 5 @ 1cb728
  1cb728: cmp dword ptr [rbx + 0x8658], 0
  1cb72f: je 0x1401cb752
  1cb731: movsxd rax, edi
  1cb734: lea rcx, [rax + rax*2]
  1cb738: mov rax, qword ptr [rbx + rsi*8 + 0x43a8]
  1cb740: mov eax, dword ptr [rax + rcx*4]
  1cb743: mov edx, 0xc
  1cb748: mov ecx, 0x90
  1cb74d: jmp 0x1401cb7f8
-- case 6 @ 1cb76d
  1cb76d: cmp dword ptr [rbx + 0x8658], 0
  1cb774: je 0x1401cb7a3
  1cb776: movsxd rax, edi
  1cb779: lea rdx, [rax + rax*2]
  1cb77d: mov rax, qword ptr [rbx + rsi*8 + 0x43a8]
  1cb785: mov edx, dword ptr [rax + rdx*4]
  1cb788: mov rcx, rbx
  1cb78b: call 0x1401c8510
  1cb790: movsxd rcx, eax
  1cb793: lea rdx, [rcx + rcx*2]
  1cb797: mov rax, qword ptr [rbx + 0x4028]
  1cb79e: mov eax, dword ptr [rax + rdx*4]
  1cb7a1: jmp 0x1401cb7af
-- case 7 @ 1cb7c5
  1cb7c5: cmp dword ptr [rbx + 0x8658], 0
  1cb7cc: je 0x1401cb7e2
  1cb7ce: movsxd rax, edi
  1cb7d1: lea rcx, [rax + rax*2]
  1cb7d5: mov rax, qword ptr [rbx + rsi*8 + 0x43a8]
  1cb7dd: mov eax, dword ptr [rax + rcx*4]
  1cb7e0: jmp 0x1401cb7ee
=== detail cmp 1cbb3f table 1cc424
  1cbb0f: lea edx, [rsi]
  1cbb11: str word ptr [rax - 0x75]
  1cbb15: iretd 
  1cbb16: call 0x1401c8d50
  1cbb1b: movsxd rcx, eax
  1cbb1e: lea r15, [rcx + rcx*4]
  1cbb22: cmp dword ptr [rdi + r15*8 + 0x439c], r12d
  1cbb2a: jle 0x1401cc3fb
  1cbb30: mov rcx, rdi
  1cbb33: call 0x1401c8d50
  1cbb38: lea r13, [rip - 0x1cbb3f]
  1cbb3f: cmp eax, 7
  1cbb42: ja 0x1401cc201
  1cbb48: cdqe 
  1cbb4a: mov ecx, dword ptr [r13 + rax*4 + 0x1cc424]
  1cbb52: add rcx, r13
  1cbb55: jmp rcx
-- case 0 @ 1cbb57
  1cbb57: mov edx, 0x112
  1cbb5c: mov rcx, rbx
  1cbb5f: call 0x1403b82a0
  1cbb64: test rax, rax
  1cbb67: je 0x1401cbb97
  1cbb69: movsx ecx, word ptr [rax + 0xa]
  1cbb6d: movd xmm2, ecx
  1cbb71: cvtdq2ps xmm2, xmm2
  1cbb74: movsx eax, word ptr [rax + 8]
  1cbb78: movd xmm1, eax
  1cbb7c: cvtdq2ps xmm1, xmm1
  1cbb7f: addss xmm2, dword ptr [rbp - 0x35]
  1cbb84: movss xmm0, dword ptr [rbp - 0x39]
  1cbb89: addss xmm0, xmm1
  1cbb8d: movss dword ptr [rbp - 0x39], xmm0
  1cbb92: movss dword ptr [rbp - 0x35], xmm2
  1cbb97: mov edx, 0x112
  1cbb9c: mov rcx, rbx
  1cbb9f: call 0x1403b82a0
  1cbba4: mov rbx, rax
  1cbba7: mov r8d, 0xc
  1cbbad: lea rdx, [rbp + 0x67]
  1cbbb1: mov rcx, qword ptr [rip + 0xa316b8]
  1cbbb8: call 0x14006d110
  1cbbbd: movsx ecx, word ptr [rbx + 0xe]
  1cbbc1: movd xmm2, ecx
  1cbbc5: cvtdq2ps xmm2, xmm2
  1cbbc8: divss xmm2, dword ptr [rbp + 0x6b]
  1cbbcd: mulss xmm2, dword ptr [rbp - 0x2d]
  1cbbd2: movsx eax, word ptr [rbx + 0xc]
  1cbbd6: movd xmm0, eax
  1cbbda: cvtdq2ps xmm0, xmm0
  1cbbdd: divss xmm0, dword ptr [rbp + 0x67]
  1cbbe2: movss xmm1, dword ptr [rbp - 0x31]
  1cbbe7: mulss xmm1, xmm0
  1cbbeb: movss dword ptr [rbp - 0x31], xmm1
  1cbbf0: movss dword ptr [rbp - 0x2d], xmm2
  1cbbf5: movsxd rax, dword ptr [rdi + 0x3fcc]
  1cbbfc: lea rcx, [rax + rax*2]
  1cbc00: mov r8, qword ptr [rdi + r15*8 + 0x43a8]
-- case 1 @ 1cbc23
  1cbc23: mov dword ptr [rsp + 0x20], 0xffffffff
  1cbc2b: mov r9d, 0x4c
  1cbc31: mov r8, rbx
  1cbc34: mov rdx, rsi
  1cbc37: lea rcx, [rbp - 0x39]
  1cbc3b: call 0x140043a20
  1cbc40: mov edx, 0x115
  1cbc45: mov rcx, rbx
  1cbc48: call 0x1403b82a0
  1cbc4d: test rax, rax
  1cbc50: je 0x1401cbc84
  1cbc52: movsx ecx, word ptr [rax + 0xa]
  1cbc56: movd xmm0, ecx
  1cbc5a: cvtdq2ps xmm0, xmm0
  1cbc5d: movsx eax, word ptr [rax + 8]
  1cbc61: movd xmm2, eax
  1cbc65: cvtdq2ps xmm2, xmm2
  1cbc68: movss xmm3, dword ptr [rbp - 0x35]
  1cbc6d: addss xmm3, xmm0
  1cbc71: movss xmm1, dword ptr [rbp - 0x39]
  1cbc76: addss xmm1, xmm2
  1cbc7a: movss dword ptr [rbp - 0x39], xmm1
  1cbc7f: movss dword ptr [rbp - 0x35], xmm3
  1cbc84: mov edx, 0x115
  1cbc89: mov rcx, rbx
  1cbc8c: call 0x1403b82a0
  1cbc91: mov rbx, rax
  1cbc94: mov r8d, 4
  1cbc9a: lea rdx, [rbp + 0x67]
  1cbc9e: mov rcx, qword ptr [rip + 0xa315cb]
  1cbca5: call 0x14006d110
  1cbcaa: movsx ecx, word ptr [rbx + 0xe]
  1cbcae: movd xmm2, ecx
  1cbcb2: cvtdq2ps xmm2, xmm2
  1cbcb5: divss xmm2, dword ptr [rbp + 0x6b]
  1cbcba: mulss xmm2, dword ptr [rbp - 0x2d]
  1cbcbf: movsx eax, word ptr [rbx + 0xc]
  1cbcc3: movd xmm0, eax
  1cbcc7: cvtdq2ps xmm0, xmm0
  1cbcca: divss xmm0, dword ptr [rbp + 0x67]
-- case 2 @ 1cbd0a
  1cbd0a: mov dword ptr [rsp + 0x20], 0xffffffff
  1cbd12: mov r9d, 0x4c
  1cbd18: mov r8, rbx
  1cbd1b: mov rdx, rsi
  1cbd1e: lea rcx, [rbp - 0x39]
  1cbd22: call 0x140043a20
  1cbd27: mov edx, 0x115
  1cbd2c: mov rcx, rbx
  1cbd2f: call 0x1403b82a0
  1cbd34: test rax, rax
  1cbd37: je 0x1401cbc84
  1cbd3d: movsx ecx, word ptr [rax + 0xa]
  1cbd41: movd xmm2, ecx
  1cbd45: cvtdq2ps xmm2, xmm2
  1cbd48: movsx eax, word ptr [rax + 8]
  1cbd4c: movd xmm1, eax
  1cbd50: cvtdq2ps xmm1, xmm1
  1cbd53: addss xmm2, dword ptr [rbp - 0x35]
  1cbd58: movss xmm0, dword ptr [rbp - 0x39]
  1cbd5d: addss xmm0, xmm1
  1cbd61: movss dword ptr [rbp - 0x39], xmm0
  1cbd66: movss dword ptr [rbp - 0x35], xmm2
  1cbd6b: jmp 0x1401cbc84
-- case 3 @ 1cbd70
  1cbd70: mov dword ptr [rsp + 0x20], 0xffffffff
  1cbd78: mov r9d, 0x4d
  1cbd7e: mov r8, rbx
  1cbd81: mov rdx, rsi
  1cbd84: lea rcx, [rbp - 0x39]
  1cbd88: call 0x140043a20
  1cbd8d: mov edx, 0x117
  1cbd92: mov rcx, rbx
  1cbd95: call 0x1403b82a0
  1cbd9a: test rax, rax
  1cbd9d: je 0x1401cbdcd
  1cbd9f: movsx ecx, word ptr [rax + 0xa]
  1cbda3: movd xmm2, ecx
  1cbda7: cvtdq2ps xmm2, xmm2
  1cbdaa: movsx eax, word ptr [rax + 8]
  1cbdae: movd xmm1, eax
  1cbdb2: cvtdq2ps xmm1, xmm1
  1cbdb5: addss xmm2, dword ptr [rbp - 0x35]
  1cbdba: movss xmm0, dword ptr [rbp - 0x39]
  1cbdbf: addss xmm0, xmm1
  1cbdc3: movss dword ptr [rbp - 0x39], xmm0
  1cbdc8: movss dword ptr [rbp - 0x35], xmm2
  1cbdcd: mov edx, 0x117
  1cbdd2: mov rcx, rbx
  1cbdd5: call 0x1403b82a0
  1cbdda: mov rbx, rax
  1cbddd: mov r8d, 3
  1cbde3: lea rdx, [rbp + 0x67]
  1cbde7: mov rcx, qword ptr [rip + 0xa31482]
  1cbdee: call 0x14006d110
  1cbdf3: movsx ecx, word ptr [rbx + 0xe]
  1cbdf7: movd xmm2, ecx
  1cbdfb: cvtdq2ps xmm2, xmm2
  1cbdfe: divss xmm2, dword ptr [rbp + 0x6b]
  1cbe03: mulss xmm2, dword ptr [rbp - 0x2d]
  1cbe08: movsx ecx, word ptr [rbx + 0xc]
  1cbe0c: movd xmm0, ecx
  1cbe10: cvtdq2ps xmm0, xmm0
  1cbe13: divss xmm0, dword ptr [rbp + 0x67]
  1cbe18: movss xmm1, dword ptr [rbp - 0x31]
-- case 4 @ 1cbe8b
  1cbe8b: mov edx, 0x116
  1cbe90: mov rcx, rbx
  1cbe93: call 0x1403b82a0
  1cbe98: test rax, rax
  1cbe9b: je 0x1401cbecb
  1cbe9d: movsx ecx, word ptr [rax + 0xa]
  1cbea1: movd xmm2, ecx
  1cbea5: cvtdq2ps xmm2, xmm2
  1cbea8: movsx eax, word ptr [rax + 8]
  1cbeac: movd xmm1, eax
  1cbeb0: cvtdq2ps xmm1, xmm1
  1cbeb3: addss xmm2, dword ptr [rbp - 0x35]
  1cbeb8: movss xmm0, dword ptr [rbp - 0x39]
  1cbebd: addss xmm0, xmm1
  1cbec1: movss dword ptr [rbp - 0x39], xmm0
  1cbec6: movss dword ptr [rbp - 0x35], xmm2
  1cbecb: mov edx, 0x116
  1cbed0: mov rcx, rbx
  1cbed3: call 0x1403b82a0
  1cbed8: mov rbx, rax
  1cbedb: mov r8d, 0xe
  1cbee1: lea rdx, [rbp + 0x67]
  1cbee5: mov rcx, qword ptr [rip + 0xa31384]
  1cbeec: call 0x14006d110
  1cbef1: movsx ecx, word ptr [rbx + 0xe]
  1cbef5: movd xmm2, ecx
  1cbef9: cvtdq2ps xmm2, xmm2
  1cbefc: divss xmm2, dword ptr [rbp + 0x6b]
  1cbf01: mulss xmm2, dword ptr [rbp - 0x2d]
  1cbf06: movsx eax, word ptr [rbx + 0xc]
  1cbf0a: movd xmm0, eax
  1cbf0e: cvtdq2ps xmm0, xmm0
  1cbf11: divss xmm0, dword ptr [rbp + 0x67]
  1cbf16: movss xmm1, dword ptr [rbp - 0x31]
  1cbf1b: mulss xmm1, xmm0
  1cbf1f: movss dword ptr [rbp - 0x31], xmm1
  1cbf24: movss dword ptr [rbp - 0x2d], xmm2
  1cbf29: movsxd rax, dword ptr [rdi + 0x3fcc]
  1cbf30: lea rcx, [rax + rax*2]
  1cbf34: mov r8, qword ptr [rdi + r15*8 + 0x43a8]
-- case 5 @ 1cbf51
  1cbf51: mov edx, 0x116
  1cbf56: mov rcx, rbx
  1cbf59: call 0x1403b82a0
  1cbf5e: test rax, rax
  1cbf61: je 0x1401cbf91
  1cbf63: movsx ecx, word ptr [rax + 0xa]
  1cbf67: movd xmm2, ecx
  1cbf6b: cvtdq2ps xmm2, xmm2
  1cbf6e: movsx eax, word ptr [rax + 8]
  1cbf72: movd xmm1, eax
  1cbf76: cvtdq2ps xmm1, xmm1
  1cbf79: addss xmm2, dword ptr [rbp - 0x35]
  1cbf7e: movss xmm0, dword ptr [rbp - 0x39]
  1cbf83: addss xmm0, xmm1
  1cbf87: movss dword ptr [rbp - 0x39], xmm0
  1cbf8c: movss dword ptr [rbp - 0x35], xmm2
  1cbf91: mov edx, 0x116
  1cbf96: mov rcx, rbx
  1cbf99: call 0x1403b82a0
  1cbf9e: mov rbx, rax
  1cbfa1: mov r8d, 0xf
  1cbfa7: lea rdx, [rbp + 0x67]
  1cbfab: mov rcx, qword ptr [rip + 0xa312be]
  1cbfb2: call 0x14006d110
  1cbfb7: movsx ecx, word ptr [rbx + 0xe]
  1cbfbb: movd xmm2, ecx
  1cbfbf: cvtdq2ps xmm2, xmm2
  1cbfc2: divss xmm2, dword ptr [rbp + 0x6b]
  1cbfc7: mulss xmm2, dword ptr [rbp - 0x2d]
  1cbfcc: movsx eax, word ptr [rbx + 0xc]
  1cbfd0: movd xmm0, eax
  1cbfd4: cvtdq2ps xmm0, xmm0
  1cbfd7: divss xmm0, dword ptr [rbp + 0x67]
  1cbfdc: movss xmm1, dword ptr [rbp - 0x31]
  1cbfe1: mulss xmm1, xmm0
  1cbfe5: movss dword ptr [rbp - 0x31], xmm1
  1cbfea: movss dword ptr [rbp - 0x2d], xmm2
  1cbfef: movsxd rax, dword ptr [rdi + 0x3fcc]
  1cbff6: lea rcx, [rax + rax*2]
  1cbffa: mov r8, qword ptr [rdi + r15*8 + 0x43a8]
-- case 6 @ 1cc017
  1cc017: mov dword ptr [rsp + 0x20], 0xffffffff
  1cc01f: mov r9d, 0x4b
  1cc025: mov r8, rbx
  1cc028: mov rdx, rsi
  1cc02b: lea rcx, [rbp - 0x39]
  1cc02f: call 0x140043a20
  1cc034: mov edx, 0x114
  1cc039: mov rcx, rbx
  1cc03c: call 0x1403b82a0
  1cc041: test rax, rax
  1cc044: je 0x1401cc078
  1cc046: movsx ecx, word ptr [rax + 0xa]
  1cc04a: movd xmm0, ecx
  1cc04e: cvtdq2ps xmm0, xmm0
  1cc051: movsx eax, word ptr [rax + 8]
  1cc055: movd xmm2, eax
  1cc059: cvtdq2ps xmm2, xmm2
  1cc05c: movss xmm3, dword ptr [rbp - 0x35]
  1cc061: addss xmm3, xmm0
  1cc065: movss xmm1, dword ptr [rbp - 0x39]
  1cc06a: addss xmm1, xmm2
  1cc06e: movss dword ptr [rbp - 0x39], xmm1
  1cc073: movss dword ptr [rbp - 0x35], xmm3
  1cc078: mov edx, 0x114
  1cc07d: mov rcx, rbx
  1cc080: call 0x1403b82a0
  1cc085: mov rbx, rax
  1cc088: mov r8d, 1
  1cc08e: lea rdx, [rbp + 0x67]
  1cc092: mov rcx, qword ptr [rip + 0xa311cf]
  1cc099: call 0x14006a510
  1cc09e: movsx ecx, word ptr [rbx + 0xe]
  1cc0a2: movd xmm2, ecx
  1cc0a6: cvtdq2ps xmm2, xmm2
  1cc0a9: divss xmm2, dword ptr [rbp + 0x6b]
  1cc0ae: mulss xmm2, dword ptr [rbp - 0x2d]
  1cc0b3: movsx eax, word ptr [rbx + 0xc]
  1cc0b7: movd xmm0, eax
  1cc0bb: cvtdq2ps xmm0, xmm0
  1cc0be: divss xmm0, dword ptr [rbp + 0x67]
-- case 7 @ 1cc11a
  1cc11a: mov edx, 0x113
  1cc11f: mov rcx, rbx
  1cc122: call 0x1403b82a0
  1cc127: test rax, rax
  1cc12a: je 0x1401cc15a
  1cc12c: movsx ecx, word ptr [rax + 0xa]
  1cc130: movd xmm2, ecx
  1cc134: cvtdq2ps xmm2, xmm2
  1cc137: movsx eax, word ptr [rax + 8]
  1cc13b: movd xmm1, eax
  1cc13f: cvtdq2ps xmm1, xmm1
  1cc142: addss xmm2, dword ptr [rbp - 0x35]
  1cc147: movss xmm0, dword ptr [rbp - 0x39]
  1cc14c: addss xmm0, xmm1
  1cc150: movss dword ptr [rbp - 0x39], xmm0
  1cc155: movss dword ptr [rbp - 0x35], xmm2
  1cc15a: mov edx, 0x113
  1cc15f: mov rcx, rbx
  1cc162: call 0x1403b82a0
  1cc167: mov rbx, rax
  1cc16a: movsxd rcx, dword ptr [rdi + 0x3fcc]
  1cc171: lea rdx, [rcx + rcx*2]
  1cc175: mov rcx, qword ptr [rdi + r15*8 + 0x43a8]
  1cc17d: xor r9d, r9d
  1cc180: mov r8d, dword ptr [rcx + rdx*4]
  1cc184: lea rdx, [rbp + 0x67]
  1cc188: mov rcx, qword ptr [rip + 0xa32fc1]
  1cc18f: call 0x14006b2e0
  1cc194: movsx ecx, word ptr [rbx + 0xe]
  1cc198: movd xmm2, ecx
  1cc19c: cvtdq2ps xmm2, xmm2
  1cc19f: divss xmm2, dword ptr [rbp + 0x6b]
  1cc1a4: mulss xmm2, dword ptr [rbp - 0x2d]
  1cc1a9: movsx eax, word ptr [rbx + 0xc]
  1cc1ad: movd xmm0, eax
  1cc1b1: cvtdq2ps xmm0, xmm0
  1cc1b4: divss xmm0, dword ptr [rbp + 0x67]
  1cc1b9: movss xmm1, dword ptr [rbp - 0x31]
  1cc1be: mulss xmm1, xmm0
  1cc1c2: movss dword ptr [rbp - 0x31], xmm1
=== frame cmp 1cd3f7 table 1cd524
  1cd3c7: add dword ptr [rax], eax
  1cd3c9: xor edx, edx
  1cd3cb: mov rcx, rax
  1cd3ce: call 0x1401cdff0
  1cd3d3: movups xmm0, xmmword ptr [rsi]
  1cd3d6: mov rcx, rdi
  1cd3d9: mov r15, rax
  1cd3dc: movups xmm1, xmmword ptr [rsi + 0x10]
  1cd3e0: xor sil, sil
  1cd3e3: mov ebp, 0x36
  1cd3e8: movups xmmword ptr [rsp + 0x30], xmm0
  1cd3ed: movups xmmword ptr [rsp + 0x40], xmm1
  1cd3f2: call 0x1401c8d50
  1cd3f7: cmp eax, 7
  1cd3fa: ja 0x1401cd4d8
  1cd400: lea rdx, [rip - 0x1cd407]
  1cd407: cdqe 
  1cd409: mov ecx, dword ptr [rdx + rax*4 + 0x1cd524]
  1cd410: add rcx, rdx
  1cd413: jmp rcx
-- case 0 @ 1cd415
  1cd415: lea rcx, [rdi + 0x4130]
  1cd41c: call 0x1402ce3a0
  1cd421: jmp 0x1401cd4d2
-- case 1 @ 1cd426
  1cd426: lea rcx, [rdi + 0x4130]
  1cd42d: call 0x1402cec20
  1cd432: jmp 0x1401cd4d2
-- case 2 @ 1cd437
  1cd437: lea rcx, [rdi + 0x4130]
  1cd43e: call 0x140190530
  1cd443: jmp 0x1401cd4d2
-- case 3 @ 1cd448
  1cd448: lea rcx, [rdi + 0x4130]
  1cd44f: call 0x1402cec40
  1cd454: jmp 0x1401cd4d2
-- case 4 @ 1cd456
  1cd456: lea rcx, [rdi + 0x4130]
  1cd45d: call 0x1402cece0
  1cd462: cmp ebx, eax
  1cd464: mov eax, 0x38
  1cd469: sete sil
  1cd46d: cmp ebx, 0x12
  1cd470: cmovne eax, ebp
  1cd473: mov ebp, eax
  1cd475: jmp 0x1401cd4d8
-- case 5 @ 1cd477
  1cd477: lea rcx, [rdi + 0x4130]
  1cd47e: call 0x1402cec50
  1cd483: cmp ebx, eax
  1cd485: sete sil
  1cd489: cmp ebx, 7
  1cd48c: je 0x1401cd493
  1cd48e: cmp ebx, 0xc
  1cd491: jne 0x1401cd4d8
  1cd493: mov ebp, 0x38
  1cd498: jmp 0x1401cd4d8
-- case 6 @ 1cd49a
  1cd49a: mov edx, ebx
  1cd49c: mov rcx, rdi
  1cd49f: call 0x1401c8510
  1cd4a4: movsxd rcx, eax
  1cd4a7: mov rax, qword ptr [rdi + 0x4028]
  1cd4ae: lea rdx, [rcx + rcx*2]
  1cd4b2: lea rcx, [rdi + 0x4130]
  1cd4b9: lea rbx, [rax + rdx*4]
  1cd4bd: call 0x1402ce620
  1cd4c2: cmp dword ptr [rbx], eax
  1cd4c4: jmp 0x1401cd4d4
-- case 7 @ 1cd4c6
  1cd4c6: lea rcx, [rdi + 0x4130]
  1cd4cd: call 0x1402ce5d0
  1cd4d2: cmp ebx, eax
  1cd4d4: sete sil
  1cd4d8: test sil, sil
  1cd4db: mov dword ptr [rsp + 0x20], 0xffffffff
  1cd4e3: mov eax, 0x37
  1cd4e8: lea rcx, [rsp + 0x30]
  1cd4ed: cmovne ebp, eax
  1cd4f0: mov r8, r15
  1cd4f3: mov r9d, ebp
  1cd4f6: mov rdx, r14
  1cd4f9: call 0x140043a20
  1cd4fe: mov byte ptr [rdi + 0x8fb0], sil
  1cd505: mov rbx, qword ptr [rsp + 0x70]
  1cd50a: mov rbp, qword ptr [rsp + 0x78]
  1cd50f: mov rsi, qword ptr [rsp + 0x80]
  1cd517: add rsp, 0x50
  1cd51b: pop r15
  1cd51d: pop r14
  1cd51f: pop rdi
  1cd520: ret 
