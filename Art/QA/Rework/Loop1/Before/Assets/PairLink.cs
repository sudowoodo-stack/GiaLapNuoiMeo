using System;
using System.Collections.Concurrent;
using System.Diagnostics;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Security.Cryptography;
using System.Text;
using System.Threading;

// One peer, one background socket owner. Frames are authenticated, not encrypted.
internal sealed class PairLink : IDisposable
{
    const int MaxBytes = 4096, Capacity = 128;
    static readonly UTF8Encoding Utf8 = new UTF8Encoding(false, true);
    readonly ConcurrentQueue<string> inbox = new ConcurrentQueue<string>();
    readonly ConcurrentQueue<byte[]> outbox = new ConcurrentQueue<byte[]>();
    readonly Stopwatch clock = Stopwatch.StartNew();
    readonly object gate = new object();
    Socket socket;
    Timer watchdog;
    volatile bool connected, closed;
    volatile string error;

    public bool Connected => connected;
    public string Error => error;
    public static PairLink Host(int port, string code, bool loopback=false) => new PairLink(null, port, code, loopback);
    public static PairLink Join(string ip, int port, string code) => new PairLink(ip ?? "", port, code);

    PairLink(string ip, int port, string code, bool loopback=false)
    {
        IPAddress address = loopback ? IPAddress.Loopback : IPAddress.Any;
        if (port < 1 || port > 65535 || (ip != null &&
            (!IPAddress.TryParse(ip, out address) || address.AddressFamily != AddressFamily.InterNetwork ||
             address.ToString() != ip || address.Equals(IPAddress.Any))))
        {
            error = "Địa chỉ IPv4 hoặc cổng không hợp lệ.";
            return;
        }
        if (code == null || code.Length != 32 || Array.Exists(code.ToCharArray(), c => !Uri.IsHexDigit(c)))
        {
            error = "Mã phòng không hợp lệ.";
            return;
        }
        var key = new byte[16];
        for (int i = 0; i < key.Length; i++) key[i] = Convert.ToByte(code.Substring(2*i, 2), 16);
        bool host = ip == null;
        try
        {
            var endpoint = new IPEndPoint(address, port);
            socket = new Socket(AddressFamily.InterNetwork, SocketType.Stream, ProtocolType.Tcp);
            if (host)
            {
                socket.Bind(endpoint);
                socket.Listen(1);
            }
            watchdog = new Timer(_ => Close("Quá thời gian chờ kết nối."), null, -1, -1);
            new Thread(() => Run(host, endpoint, key)) { IsBackground = true }.Start();
        }
        catch (SocketException) { Close("Không mở được cổng mạng. Kiểm tra cổng đang dùng."); }
    }

    public bool Send(string message)
    {
        if (!connected || string.IsNullOrEmpty(message) || message.Length > MaxBytes || outbox.Count >= Capacity) return false;
        try
        {
            var bytes = Utf8.GetBytes(message);
            if (bytes.Length > MaxBytes) return false;
            outbox.Enqueue(bytes);
            return true;
        }
        catch (EncoderFallbackException) { return false; }
    }

    public bool TryRead(out string message) => inbox.TryDequeue(out message);
    public void Dispose() => Close(null);

    void Close(string reason)
    {
        lock (gate)
        {
            if (closed) return;
            closed = true;
            connected = false;
            error = reason;
            watchdog?.Dispose();
            socket?.Dispose();
        }
    }

    void Run(bool host, IPEndPoint endpoint, byte[] key)
    {
        try
        {
            if (host)
            {
                var peer = socket.Accept();
                lock (gate)
                {
                    if (closed) { peer.Dispose(); return; }
                    socket.Dispose();
                    socket = peer;
                }
            }
            watchdog.Change(8000, -1);
            if (!host) socket.Connect(endpoint);
            socket.NoDelay = true;
            using (var stream = new NetworkStream(socket, false))
            using (var auth = new HMACSHA256(key))
            {
                // Canonical transcript: purpose, host nonce, guest nonce.
                var transcript = new byte[65];
                int first = host ? 1 : 33, second = host ? 33 : 1;
                using (var rng = RandomNumberGenerator.Create()) rng.GetBytes(transcript, first, 32);
                stream.Write(transcript, first, 32);
                Read(stream, transcript, second, 32);
                byte[] Derive(int purpose)
                {
                    transcript[0] = (byte)purpose;
                    return auth.ComputeHash(transcript);
                }
                if (!host) stream.Write(Derive(2), 0, 32);
                Verify(stream, Derive(host ? 2 : 1));
                if (host) stream.Write(Derive(1), 0, 32);
                using (var tx = new HMACSHA256(Derive(host ? 3 : 4)))
                using (var rx = new HMACSHA256(Derive(host ? 4 : 3)))
                    Pump(stream, tx, rx);
            }
        }
        catch (Exception ex)
        {
            Close(ex is InvalidDataException ? (connected ? "Gói tin không hợp lệ." : "Sai mã phòng hoặc phiên không hợp lệ.") :
                connected ? "Đã mất kết nối với bạn chơi." : "Không kết nối được. Kiểm tra IP, cổng và mã phòng.");
        }
        finally { Array.Clear(key, 0, key.Length); }
    }

    static void Read(Stream stream, byte[] data, int offset, int size)
    {
        while (size > 0)
        {
            int n = stream.Read(data, offset, size);
            if (n == 0) throw new EndOfStreamException();
            offset += n;
            size -= n;
        }
    }

    static void Verify(Stream stream, byte[] expected)
    {
        var tag = new byte[32];
        Read(stream, tag, 0, tag.Length);
        if (!CryptographicOperations.FixedTimeEquals(expected, tag)) throw new InvalidDataException();
    }

    void Pump(NetworkStream stream, HMACSHA256 tx, HMACSHA256 rx)
    {
        lock (gate)
        {
            if (closed) return;
            watchdog.Change(12000, -1);
            connected = true;
        }
        // Implicit sequence (8 bytes, big endian) is signed with length + UTF-8.
        // Zero length is a heartbeat. On wire: uint16 length, payload, 32-byte MAC.
        var frame = new byte[10 + MaxBytes + 32];
        ulong sent = 0, received = 0;
        long window = clock.ElapsedMilliseconds, lastSend = window;
        int count = 0;
        while (!closed)
        {
            long now = clock.ElapsedMilliseconds;
            if (outbox.TryDequeue(out var data) || now - lastSend >= 3000)
            {
                int size = data?.Length ?? 0;
                frame[8] = (byte)(size >> 8);
                frame[9] = (byte)size;
                data?.CopyTo(frame, 10);
                Sign(tx, sent++, size).CopyTo(frame, 10 + size);
                stream.Write(frame, 8, 34 + size);
                lastSend = now;
            }
            if (!socket.Poll(outbox.IsEmpty ? 8000 : 0, SelectMode.SelectRead)) continue;
            if (now - window >= 1000) { count = 0; window = now; }
            if (++count > 180 || inbox.Count >= Capacity) { Close("Nhận quá nhiều dữ liệu."); return; }
            Read(stream, frame, 8, 2);
            int length = (frame[8] << 8) | frame[9];
            if (length > MaxBytes) throw new InvalidDataException();
            Read(stream, frame, 10, length);
            Verify(stream, Sign(rx, received++, length));
            watchdog.Change(12000, -1);
            if (length > 0) inbox.Enqueue(Utf8.GetString(frame, 10, length));
        }

        byte[] Sign(HMACSHA256 mac, ulong sequence, int size)
        {
            for (int i = 7; i >= 0; --i) { frame[i] = (byte)sequence; sequence >>= 8; }
            return mac.ComputeHash(frame, 0, 10 + size);
        }
    }
}
