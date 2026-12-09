//! First possible third Tor degree. Count the orbits of all binary strings
//! under the symmetry constraints of the two overlapping relation windows.
const std = @import("std");

const Counts = struct {
    words: u32,
    first_window: u32,
    both_windows: u32,
};

fn representative(parents: []u32, start: u32) u32 {
    var vertex = start;
    while (parents[vertex] != vertex) {
        parents[vertex] = parents[parents[vertex]];
        vertex = parents[vertex];
    }
    return vertex;
}

fn imposeWindow(parents: []u32, count: *u32, width: u5, first: usize) void {
    const end = first + @as(usize, width) * 4 - 1;
    for (first..end - width) |a| {
        const low = @as(u32, 1) << @intCast(a);
        const high = @as(u32, 1) << @intCast(a + width);
        for (0..parents.len) |index| {
            const word: u32 = @intCast(index);
            // Visit exactly one member of each two-word transposition orbit.
            if ((word & low) != 0 or (word & high) == 0) continue;
            const x = representative(parents, word);
            const y = representative(parents, word ^ low ^ high);
            if (x != y) {
                parents[y] = x;
                count.* -= 1;
            }
        }
    }
}

fn compute(allocator: std.mem.Allocator, width: u5) !Counts {
    if (width < 1 or width > 5) return error.UnsupportedWidth;
    const words = @as(u32, 1) << (width * 4);
    const parents = try allocator.alloc(u32, words);
    defer allocator.free(parents);
    for (parents, 0..) |*v, i| v.* = @intCast(i);
    var count = words;
    imposeWindow(parents, &count, width, 0);
    const first_window = count;
    imposeWindow(parents, &count, width, 1);
    return .{ .words = words, .first_window = first_window, .both_windows = count };
}

pub fn main() !void {
    std.debug.print("width  words  first-window  both-windows\n", .{});
    for (1..6) |index| {
        const width: u5 = @intCast(index);
        const result = try compute(std.heap.page_allocator, width);
        const factor = std.math.pow(u32, 5, width - 1);
        std.debug.print("{d}  {d}  {d}  {d}\n", .{ width, result.words, result.first_window, result.both_windows });
        if (result.first_window != 8 * factor or result.both_windows != 5 * factor)
            return error.RankMismatch;
    }
}

test "both ends are necessary to identify the two-window intersection" {
    const result = try compute(std.testing.allocator, 3);
    try std.testing.expectEqual(@as(u32, 4096), result.words);
    try std.testing.expectEqual(@as(u32, 200), result.first_window);
    try std.testing.expectEqual(@as(u32, 125), result.both_windows);
}

test "unsupported widths fail before allocating the exhaustive state space" {
    try std.testing.expectError(error.UnsupportedWidth, compute(std.testing.allocator, 0));
    try std.testing.expectError(error.UnsupportedWidth, compute(std.testing.allocator, 6));
}
