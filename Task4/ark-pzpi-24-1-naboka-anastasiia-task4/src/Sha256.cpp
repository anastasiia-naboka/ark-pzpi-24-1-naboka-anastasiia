#include "Sha256.h"
#include <string.h>
#include <stdio.h>

#define ROTR(x, n) (((x) >> (n)) | ((x) << (32 - (n))))
#define CH(x, y, z)  (((x) & (y)) ^ (~(x) & (z)))
#define MAJ(x, y, z) (((x) & (y)) ^ ((x) & (z)) ^ ((y) & (z)))
#define EP0(x) (ROTR(x, 2) ^ ROTR(x, 13) ^ ROTR(x, 22))
#define EP1(x) (ROTR(x, 6) ^ ROTR(x, 11) ^ ROTR(x, 25))
#define SIG0(x) (ROTR(x, 7) ^ ROTR(x, 18) ^ ((x) >> 3))
#define SIG1(x) (ROTR(x, 17) ^ ROTR(x, 19) ^ ((x) >> 10))

static const uint32_t K[64] = {
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
};

Sha256::Sha256() {
    _state[0] = 0x6a09e667;
    _state[1] = 0xbb67ae85;
    _state[2] = 0x3c6ef372;
    _state[3] = 0xa54ff53a;
    _state[4] = 0x510e527f;
    _state[5] = 0x9b05688c;
    _state[6] = 0x1f83d9ab;
    _state[7] = 0x5be0cd19;
    _bitCount = 0;
}

void Sha256::transform(const uint8_t chunk[64]) {
    uint32_t w[64];
    for (int i = 0; i < 16; ++i) {
        w[i] = (chunk[i * 4] << 24) | (chunk[i * 4 + 1] << 16) | (chunk[i * 4 + 2] << 8) | (chunk[i * 4 + 3]);
    }
    for (int i = 16; i < 64; ++i) {
        w[i] = SIG1(w[i - 2]) + w[i - 7] + SIG0(w[i - 15]) + w[i - 16];
    }

    uint32_t a = _state[0], b = _state[1], c = _state[2], d = _state[3];
    uint32_t e = _state[4], f = _state[5], g = _state[6], h = _state[7];

    for (int i = 0; i < 64; ++i) {
        uint32_t t1 = h + EP1(e) + CH(e, f, g) + K[i] + w[i];
        uint32_t t2 = EP0(a) + MAJ(a, b, c);
        h = g; g = f; f = e; e = d + t1;
        d = c; c = b; b = a; a = t1 + t2;
    }

    _state[0] += a; _state[1] += b; _state[2] += c; _state[3] += d;
    _state[4] += e; _state[5] += f; _state[6] += g; _state[7] += h;
}

void Sha256::update(const uint8_t* data, size_t length) {
    size_t bufferIdx = (_bitCount / 8) % 64;
    _bitCount += length * 8;

    for (size_t i = 0; i < length; ++i) {
        _buffer[bufferIdx++] = data[i];
        if (bufferIdx == 64) {
            transform(_buffer);
            bufferIdx = 0;
        }
    }
}

void Sha256::update(const char* data) {
    update(reinterpret_cast<const uint8_t*>(data), strlen(data));
}

void Sha256::finalize(uint8_t hash[32]) {
    size_t bufferIdx = (_bitCount / 8) % 64;
    _buffer[bufferIdx++] = 0x80;

    if (bufferIdx > 56) {
        memset(_buffer + bufferIdx, 0, 64 - bufferIdx);
        transform(_buffer);
        bufferIdx = 0;
    }
    memset(_buffer + bufferIdx, 0, 56 - bufferIdx);

    for (int i = 0; i < 8; ++i) {
        _buffer[56 + i] = (_bitCount >> (56 - i * 8)) & 0xFF;
    }
    transform(_buffer);

    for (int i = 0; i < 8; ++i) {
        hash[i * 4]     = (_state[i] >> 24) & 0xFF;
        hash[i * 4 + 1] = (_state[i] >> 16) & 0xFF;
        hash[i * 4 + 2] = (_state[i] >> 8)  & 0xFF;
        hash[i * 4 + 3] = _state[i] & 0xFF;
    }
}

void Sha256::computeHex(const char* payload, char* outputHex) {
    Sha256 hasher;
    hasher.update(payload);
    uint8_t rawHash[32];
    hasher.finalize(rawHash);

    for (int i = 0; i < 32; ++i) {
        sprintf(outputHex + (i * 2), "%02x", rawHash[i]);
    }
    outputHex[64] = '\0';
}