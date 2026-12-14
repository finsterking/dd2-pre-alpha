##### 0x47fe0 ['0x47fe0', '0x4802a']
47fe0: test edx, edx
47fe2: jne 0x2b5ed7ff0
47fe4: mov eax, 1
47fe9: ret 
47fea: nop word ptr [rax + rax]
47ff0: jle 0x2b5ed8020
47ff2: mov eax, dword ptr [rip + 0x6ee50c]   ; 736504
47ff8: add eax, eax
47ffa: cmp edx, eax
47ffc: jg 0x2b5ed8020
47ffe: lea ecx, [rdx - 1]
48001: lea rax, [rip + 0x6ee4f8]   ; 736500
48008: mov edx, ecx
4800a: shl ecx, 0x1f
4800d: sar edx, 1
4800f: or ecx, dword ptr [rax + rdx*4 + 0x24]
48013: jmp 0x2b5e95f90
48018: nop dword ptr [rax + rax]
48020: mov ecx, 0x1ff
48025: jmp 0x2b5e95f90
##### 0xb1c80 ['0xb1c80', '0xb1d34']
b1c80: push rsi
b1c81: push rbx
b1c82: sub rsp, 0x28
b1c86: mov rsi, rcx
b1c89: mov ebx, edx
b1c8b: call qword ptr [rip + 0x6866af]   ; 738340
b1c91: cmp eax, 8
b1c94: je 0x2b5f41cf8
b1c96: cmp eax, 9
b1c99: je 0x2b5f41cc0
b1c9b: mov edx, ebx
b1c9d: mov rcx, rsi
b1ca0: call qword ptr [rip + 0x686692]   ; 738338
b1ca6: mov rdx, qword ptr [rsi + 0x4028]
b1cad: cdqe 
b1caf: lea rax, [rax + rax*2]
b1cb3: lea rax, [rdx + rax*4]
b1cb7: mov eax, dword ptr [rax]
b1cb9: add rsp, 0x28
b1cbd: pop rbx
b1cbe: pop rsi
b1cbf: ret 
b1cc0: cmp dword ptr [rip + 0x684841], 0xa   ; 736508
b1cc7: jne 0x2b5f41c9b
b1cc9: mov rcx, rsi
b1ccc: call 0x2b5f417a0   ; fn b17a0
b1cd1: test ebx, ebx
b1cd3: js 0x2b5f41d30
b1cd5: xor eax, eax
b1cd7: cmp ebx, dword ptr [rip + 0x663c63]   ; 715940
b1cdd: cmovge rbx, rax
b1ce1: lea rax, [rip + 0x663c38]   ; 715920
b1ce8: mov eax, dword ptr [rax + rbx*4 + 0x628]
b1cef: jmp 0x2b5f41cb9
b1cf1: nop dword ptr [rax]
b1cf8: test ebx, ebx
b1cfa: jle 0x2b5f41d28
b1cfc: mov eax, dword ptr [rip + 0x684802]   ; 736504
b1d02: add eax, eax
b1d04: cmp ebx, eax
b1d06: jg 0x2b5f41d28
b1d08: lea eax, [rbx - 1]
b1d0b: lea rdx, [rip + 0x6847ee]   ; 736500
b1d12: mov ecx, eax
b1d14: shl eax, 0x1f
b1d17: sar ecx, 1
b1d19: or eax, dword ptr [rdx + rcx*4 + 0x24]
b1d1d: add rsp, 0x28
b1d21: pop rbx
b1d22: pop rsi
b1d23: ret 
b1d24: nop dword ptr [rax]
b1d28: mov eax, 0x1ff
b1d2d: jmp 0x2b5f41cb9
b1d2f: nop 
b1d30: xor ebx, ebx
b1d32: jmp 0x2b5f41ce1
##### 0xb1d40 ['0xb1d40', '0xb1d9d']
b1d40: push rbx
b1d41: sub rsp, 0x20
b1d45: mov ebx, edx
b1d47: test edx, edx
b1d49: jne 0x2b5f41d78
b1d4b: mov dword ptr [rip + 0x664973], 0   ; 7166c8
b1d55: mov eax, dword ptr [rip + 0x674989]   ; 7266e4
b1d5b: test eax, eax
b1d5d: jne 0x2b5f41d90
b1d5f: call 0x2b5f417a0   ; fn b17a0
b1d64: xor eax, eax
b1d66: cmp dword ptr [rip + 0x663bd4], ebx   ; 715940
b1d6c: setg al
b1d6f: add rsp, 0x20
b1d73: pop rbx
b1d74: ret 
b1d75: nop dword ptr [rax]
b1d78: call 0x2b5f417a0   ; fn b17a0
b1d7d: xor eax, eax
b1d7f: test ebx, ebx
b1d81: jns 0x2b5f41d64
b1d83: add rsp, 0x20
b1d87: pop rbx
b1d88: ret 
b1d89: nop dword ptr [rax]
b1d90: mov qword ptr [rip + 0x663b8d], 0   ; 715928
b1d9b: jmp 0x2b5f41d5f
##### 0x58480 ['0x58480', '0x58524']
58480: push rsi
58481: push rbx
58482: sub rsp, 0x48
58486: mov eax, dword ptr [rcx + 0x8658]
5848c: mov rbx, rcx
5848f: test eax, eax
58491: je 0x2b5ee84d0
58493: test r8, r8
58496: je 0x2b5ee84d0
58498: movsxd rdx, edx
5849b: lea rax, [rdx + rdx*2]
5849f: mov eax, dword ptr [r8 + rax*4]
584a3: test eax, eax
584a5: jle 0x2b5ee8518
584a7: mov esi, dword ptr [rip + 0x6de057]   ; 736504
584ad: lea edx, [rsi + rsi]
584b0: cmp eax, edx
584b2: jg 0x2b5ee8518
584b4: sub eax, 1
584b7: lea rdx, [rip + 0x6de042]   ; 736500
584be: mov ecx, eax
584c0: shl eax, 0x1f
584c3: sar ecx, 1
584c5: or eax, dword ptr [rdx + rcx*4 + 0x24]
584c9: add rsp, 0x48
584cd: pop rbx
584ce: pop rsi
584cf: ret 
584d0: mov esi, dword ptr [rbx + 0x3fc8]
584d6: mov ecx, esi
584d8: call 0x2b60d9b90   ; fn 249b90
584dd: mov rcx, rax
584e0: test rax, rax
584e3: je 0x2b5ee84fd
584e5: lea rdx, [rsp + 0x30]
584ea: mov qword ptr [rsp + 0x28], rax
584ef: call 0x2b5e99fc0   ; fn 9fc0
584f4: mov rcx, qword ptr [rsp + 0x28]
584f9: test eax, eax
584fb: jne 0x2b5ee8504
584fd: lea rcx, [rbx + 0x4130]
58504: mov edx, esi
58506: add rsp, 0x48
5850a: pop rbx
5850b: pop rsi
5850c: jmp 0x2b5ee7d40
58511: nop dword ptr [rax]
58518: mov eax, 0x1ff
5851d: add rsp, 0x48
58521: pop rbx
58522: pop rsi
58523: ret 
##### 0x583f0 ['0x583f0', '0x5847f']
583f0: push rdi
583f1: push rsi
583f2: push rbx
583f3: sub rsp, 0x40
583f7: mov rsi, rcx
583fa: test edx, edx
583fc: jle 0x2b5ee8478
583fe: mov eax, dword ptr [rip + 0x6de100]   ; 736504
58404: add eax, eax
58406: cmp edx, eax
58408: jg 0x2b5ee8478
5840a: lea ebx, [rdx - 1]
5840d: lea rax, [rip + 0x6de0ec]   ; 736500
58414: mov edx, ebx
58416: shl ebx, 0x1f
58419: sar edx, 1
5841b: or ebx, dword ptr [rax + rdx*4 + 0x24]
5841f: mov edi, dword ptr [rsi + 0x3fc8]
58425: mov ecx, edi
58427: call 0x2b60d9b90   ; fn 249b90
5842c: mov rcx, rax
5842f: test rax, rax
58432: je 0x2b5ee8468
58434: lea rdx, [rsp + 0x30]
58439: mov qword ptr [rsp + 0x28], rax
5843e: call 0x2b5e99fc0   ; fn 9fc0
58443: mov rcx, qword ptr [rsp + 0x28]
58448: test eax, eax
5844a: je 0x2b5ee8468
5844c: mov edx, edi
5844e: call 0x2b5ee7d40   ; fn 57d40
58453: cmp eax, ebx
58455: sete al
58458: movzx eax, al
5845b: add rsp, 0x40
5845f: pop rbx
58460: pop rsi
58461: pop rdi
58462: ret 
58463: nop dword ptr [rax + rax]
58468: lea rcx, [rsi + 0x4130]
5846f: jmp 0x2b5ee844c
58471: nop dword ptr [rax]
58478: mov ebx, 0x1ff
5847d: jmp 0x2b5ee841f
##### 0x13b40 ['0x13b40', '0x13d8f']
13b40: push rbx
13b41: sub rsp, 0x30
13b45: mov r9d, r8d
13b48: cmp ecx, 0x8a
13b4e: jne 0x2b5ea3c30
13b54: cmp edx, 0xc
13b57: jne 0x2b5ea3c30
13b5d: cmp r8d, 8
13b61: je 0x2b5ea3b7a
13b63: cmp r8d, 9
13b67: jne 0x2b5ea3c30
13b6d: cmp dword ptr [rip + 0x722994], 0xa   ; 736508
13b74: jne 0x2b5ea3c30
13b7a: mov ecx, 0x8a
13b7f: mov dword ptr [rsp + 0x2c], r9d
13b84: mov r8d, 6
13b8a: mov edx, 0xc
13b8f: call qword ptr [rip + 0x7247bb]   ; 738350
13b95: mov rcx, rax
13b98: test rax, rax
13b9b: je 0x2b5ea3d33
13ba1: mov r9d, dword ptr [rsp + 0x2c]
13ba6: mov eax, dword ptr [rip + 0x25958c]   ; 26d138
13bac: cmp r9d, 9
13bb0: sete r8b
13bb4: sete dl
13bb7: movzx r8d, r8b
13bbb: test eax, eax
13bbd: js 0x2b5ea3c70
13bc3: test eax, eax
13bc5: je 0x2b5ea3c44
13bc7: movzx eax, word ptr [rcx]
13bca: test ax, ax
13bcd: jne 0x2b5ea3bf1
13bcf: jmp 0x2b5ea3cb0
13bd4: nop 
13bd5: nop word ptr cs:[rax + rax]
13be0: movzx eax, word ptr [rcx + 2]
13be4: add rcx, 2
13be8: test ax, ax
13beb: je 0x2b5ea3cb0
13bf1: cmp ax, 0x7f
13bf5: jbe 0x2b5ea3be0
13bf7: cmp r9d, 9
13bfb: je 0x2b5ea3d58
13c01: movdqa xmm0, xmmword ptr [rip + 0x2b7677]   ; 2cb280
13c09: mov rax, qword ptr [rip + 0x2b7680]   ; 2cb290
13c10: movzx ebx, dl
13c13: lea rcx, [rip + 0x591466]   ; 5a5080
13c1a: mov qword ptr [rip + 0x59146f], rax   ; 5a5090
13c21: movaps xmmword ptr [rip + 0x591458], xmm0   ; 5a5080
13c28: jmp 0x2b5ea3d29
13c2d: nop dword ptr [rax]
13c30: mov r8d, r9d
13c33: add rsp, 0x30
13c37: pop rbx
13c38: jmp qword ptr [rip + 0x724711]   ; 738350
13c3f: nop 
13c40: add rcx, 1
13c44: movzx eax, byte ptr [rcx]
13c47: test al, al
13c49: je 0x2b5ea3c83
13c4b: test al, al
13c4d: jns 0x2b5ea3c40
13c4f: lea rax, [rip + 0x2b75ea]   ; 2cb240
13c56: cmp r9d, 9
13c5a: lea rcx, [rip + 0x2b7607]   ; 2cb268
13c61: cmove rax, rcx
13c65: jmp 0x2b5ea3c8e
13c67: nop word ptr [rax + rax]
13c70: cmp byte ptr [rcx], 0
13c73: jne 0x2b5ea3d40
13c79: mov dword ptr [rip + 0x2594b5], 0   ; 26d138
13c83: lea rax, [rip + 0x2b7636]   ; 2cb2c0
13c8a: mov rax, qword ptr [rax + r8*8]
13c8e: movzx ecx, dl
13c91: lea rdx, [rip + 0x591368]   ; 5a5000
13c98: shl rcx, 6
13c9c: add rcx, rdx
13c9f: mov rdx, rax
13ca2: add rsp, 0x30
13ca6: pop rbx
13ca7: jmp 0x2b60fc928
13cac: nop dword ptr [rax]
13cb0: lea rax, [rip + 0x2b7609]   ; 2cb2c0
13cb7: mov r11, qword ptr [rax + r8*8]
13cbb: movsx ax, byte ptr [r11]
13cc0: test al, al
13cc2: je 0x2b5ea3d80
13cc8: movzx r10d, dl
13ccc: lea rcx, [rip + 0x5913ad]   ; 5a5080
13cd3: movzx ebx, dl
13cd6: mov edx, 1
13cdb: shl r10, 6
13cdf: add r10, rcx
13ce2: nop dword ptr [rax + rax]
13cea: nop word ptr cs:[rax + rax]
13cf5: nop word ptr cs:[rax + rax]
13d00: mov word ptr [r10 + rdx*2 - 2], ax
13d06: mov r9, rdx
13d09: add rdx, 1
13d0d: movsx ax, byte ptr [r11 + rdx - 1]
13d14: test al, al
13d16: jne 0x2b5ea3d00
13d18: mov r9d, r9d
13d1b: shl r8, 5
13d1f: xor eax, eax
13d21: add r8, r9
13d24: mov word ptr [rcx + r8*2], ax
13d29: mov rdx, rbx
13d2c: shl rdx, 6
13d30: add rcx, rdx
13d33: mov rax, rcx
13d36: add rsp, 0x30
13d3a: pop rbx
13d3b: ret 
13d3c: nop dword ptr [rax]
13d40: xor eax, eax
13d42: cmp byte ptr [rcx + 1], 0
13d46: sete al
13d49: mov dword ptr [rip + 0x2593e9], eax   ; 26d138
13d4f: jmp 0x2b5ea3bc3
13d54: nop dword ptr [rax]
13d58: mov rax, qword ptr [rip + 0x2b7539]   ; 2cb298
13d5f: movzx ebx, dl
13d62: lea rcx, [rip + 0x591317]   ; 5a5080
13d69: mov qword ptr [rip + 0x591350], rax   ; 5a50c0
13d70: movzx eax, word ptr [rip + 0x2b7529]   ; 2cb2a0
13d77: mov word ptr [rip + 0x59134a], ax   ; 5a50c8
13d7e: jmp 0x2b5ea3d29
13d80: xor r9d, r9d
13d83: movzx ebx, dl
13d86: lea rcx, [rip + 0x5912f3]   ; 5a5080
13d8d: jmp 0x2b5ea3d18
##### 0x6020 ['0x6020', '0x6025']
6020: jmp 0x2b5e95f10
##### 0x6000 ['0x6000', '0x601c']
6000: sub rsp, 0x28
6004: mov r11d, ecx
6007: call 0x2b5e95f10   ; fn 5f10
600c: test eax, eax
600e: mov eax, 0x1ff
6013: cmove eax, r11d
6017: add rsp, 0x28
601b: ret 
##### 0x57f50 ['0x57f50', '0x581d5']
57f50: push r13
57f52: push r12
57f54: push rbp
57f55: push rdi
57f56: push rsi
57f57: push rbx
57f58: sub rsp, 0xd8
57f5f: mov rsi, qword ptr [rip + 0x6de5aa]   ; 736510
57f66: mov r12d, dword ptr [r8 + 0x3fc8]
57f6d: mov rbx, rcx
57f70: mov ecx, r12d
57f73: mov rbp, rdx
57f76: mov rdi, r8
57f79: call 0x2b60d9b90   ; fn 249b90
57f7e: mov r13, rax
57f81: test rax, rax
57f84: je 0x2b5ee81b8
57f8a: lea rdx, [rsp + 0x90]
57f92: mov rcx, rax
57f95: call 0x2b5e99fc0   ; fn 9fc0
57f9a: test eax, eax
57f9c: je 0x2b5ee81b8
57fa2: mov edx, r12d
57fa5: mov rcx, r13
57fa8: call 0x2b5ee7d40   ; fn 57d40
57fad: mov ecx, 3
57fb2: mov r12d, eax
57fb5: lea rax, [rsi + 0x27ffb0]
57fbc: call rax
57fbe: mov rdi, rax
57fc1: test rax, rax
57fc4: je 0x2b5ee81a3
57fca: mov eax, dword ptr [rip + 0x6de510]   ; 7364e0
57fd0: movss xmm0, dword ptr [rbx]
57fd4: lea r13, [rsi + 0x3b82a0]
57fdb: pxor xmm1, xmm1
57fdf: test eax, eax
57fe1: jne 0x2b5ee81c8
57fe7: addss xmm0, xmm1
57feb: mov r8, rdi
57fee: mov r9d, 8
57ff4: mov rdx, rbp
57ff7: lea rax, [rsi + 0x43a20]
57ffe: mov rcx, rbx
58001: movss dword ptr [rbx], xmm0
58005: mov dword ptr [rsp + 0x20], 0xffffffff
5800d: call rax
5800f: mov rcx, rdi
58012: mov edx, 0x65
58017: call r13
5801a: mov rcx, qword ptr [rsi + 0xbfd268]
58021: mov rdi, rax
58024: test rax, rax
58027: je 0x2b5ee81a3
5802d: test rcx, rcx
58030: je 0x2b5ee81a3
58036: pxor xmm1, xmm1
5803a: lea rdx, [rsp + 0x50]
5803f: lea rax, [rsi + 0x6a510]
58046: mov r8d, 1
5804c: movaps xmmword ptr [rsp + 0x50], xmm1
58051: movaps xmmword ptr [rsp + 0x60], xmm1
58056: movaps xmmword ptr [rsp + 0x70], xmm1
5805b: movaps xmmword ptr [rsp + 0x80], xmm1
58063: movdqu xmm1, xmmword ptr [rbx]
58067: movaps xmmword ptr [rsp + 0x30], xmm1
5806c: movdqu xmm1, xmmword ptr [rbx + 0x10]
58071: movaps xmmword ptr [rsp + 0x40], xmm1
58076: call rax
58078: movss xmm3, dword ptr [rsp + 0x50]
5807e: pxor xmm1, xmm1
58082: comiss xmm1, xmm3
58085: jae 0x2b5ee81a3
5808b: movss xmm5, dword ptr [rsp + 0x54]
58091: comiss xmm1, xmm5
58094: jae 0x2b5ee81a3
5809a: movsx eax, word ptr [rdi + 8]
5809e: pxor xmm1, xmm1
580a2: pxor xmm4, xmm4
580a6: pxor xmm2, xmm2
580aa: pxor xmm0, xmm0
580ae: lea rcx, [rsp + 0x90]
580b6: mov r13d, r12d
580b9: cvtsi2ss xmm1, eax
580bd: movsx eax, word ptr [rdi + 0xa]
580c1: addss xmm1, dword ptr [rsp + 0x30]
580c7: and r13d, 0x7fffffff
580ce: cvtsi2ss xmm4, eax
580d2: movsx eax, word ptr [rdi + 0xc]
580d6: addss xmm4, dword ptr [rsp + 0x34]
580dc: cvtsi2ss xmm2, eax
580e0: movsx eax, word ptr [rdi + 0xe]
580e4: movaps xmmword ptr [rsp + 0x90], xmm0
580ec: unpcklps xmm1, xmm4
580ef: movaps xmmword ptr [rsp + 0xa0], xmm0
580f7: movaps xmmword ptr [rsp + 0xb0], xmm0
580ff: movaps xmmword ptr [rsp + 0xc0], xmm0
58107: divss xmm2, xmm3
5810b: pxor xmm3, xmm3
5810f: cvtsi2ss xmm3, eax
58113: lea rax, [rsi + 0x276700]
5811a: divss xmm3, xmm5
5811e: mulss xmm2, dword ptr [rbx + 8]
58123: mulss xmm3, dword ptr [rbx + 0xc]
58128: unpcklps xmm2, xmm3
5812b: movlhps xmm1, xmm2
5812e: movaps xmmword ptr [rsp + 0x30], xmm1
58133: call rax
58135: lea rax, [rsi + 0x277b10]
5813c: mov edx, r12d
5813f: lea rcx, [rsp + 0x90]
58147: call rax
58149: lea rax, [rsi + 0x277990]
58150: lea rcx, [rsp + 0x90]
58158: call rax
5815a: test al, al
5815c: mov eax, 0
58161: je 0x2b5ee8175
58163: lea rax, [rsi + 0x276de0]
5816a: lea rcx, [rsp + 0x90]
58172: call rax
58174: cwde 
58175: lea rcx, [rsp + 0x30]
5817a: mov dword ptr [rsp + 0x20], eax
5817e: xor r9d, r9d
58181: mov r8d, r13d
58184: lea r10, [rsi + 0x2c6880]
5818b: mov rdx, rbp
5818e: add rsi, 0x3200
58195: call r10
58198: lea rcx, [rsp + 0x90]
581a0: call rsi
581a2: nop 
581a3: add rsp, 0xd8
581aa: pop rbx
581ab: pop rsi
581ac: pop rdi
581ad: pop rbp
581ae: pop r12
581b0: pop r13
581b2: ret 
581b3: nop dword ptr [rax + rax]
581b8: lea r13, [rdi + 0x4130]
581bf: jmp 0x2b5ee7fa2
581c4: nop dword ptr [rax]
581c8: pxor xmm1, xmm1
581cc: cvtsi2ss xmm1, eax
581d0: jmp 0x2b5ee7fe7
